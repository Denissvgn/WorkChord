"""Dispatch reconciliation through disposable WorkChord queues, host slots and provider refs."""

import asyncio
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from datetime import timedelta
from hashlib import sha256
import json
from io import StringIO
import multiprocessing
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace
import tomllib

import httpx
import pytest
from sqlalchemy import select, update

from app.cli import iteration_publish as cli
from app.config import get_settings
from app.main import app
from app.models.agent import AgentActor, AgentModelBinding, AgentModelCatalogEntry, AgentTaskAssignment
from app.models.delivery_dependency import DeliveryDependency
from app.models.external_link import ExternalLink
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.supplier_quota import SupplierAccount, SupplierQuotaWindow, SupplierQuotaWindowState
from app.models.task import Task, TaskDependency
from app.models.team_member import TeamMember, TeamMemberProfile
from tests.test_schedule_follows_actual_dates import _begin_next, _client, _headers, _seed
from app.services import supplier_capacity_service
from app.services.agent_service import hash_api_key
from tests.test_agent_team_setup_qualification import provision_ready_topology
from tests.test_agent_discovery_report import WORKER_SCOPES, frozen_working_day
from tests.test_delivery_merge_prerequisites import accept, observe
from tests.test_delivery_scenarios import delivery_store


CATALOG = "implementation-routine"
ALIAS = "gpt-fixture"
REPO = "example/project"
URL = f"https://github.com/{REPO}"


def git(root, *args):
    return subprocess.check_output(["git", "-C", root, *args], text=True).strip()


class DispatchFixtureProvider:
    def __init__(self, root):
        subprocess.run(["git", "init", "-q", "-b", "trunk", root], check=True)
        git(root, "config", "user.name", "Fixture")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "remote", "add", "origin", URL)
        git(root, "commit", "--allow-empty", "-qm", "Base")
        self.root = root
        self.base = git(root, "rev-parse", "HEAD")
        git(root, "switch", "--no-track", "-qc", "reviewed", self.base)
        git(root, "commit", "--allow-empty", "-qm", "Reviewed change")
        self.head = git(root, "rev-parse", "HEAD")
        self.pr = {"number": 1, "url": f"{URL}/pull/1", "headRefName": "reviewed", "headRefOid": self.head,
                   "baseRefName": "trunk", "baseRefOid": self.base, "state": "OPEN", "isDraft": True,
                   "headRepository": {"nameWithOwner": REPO}, "isCrossRepository": False}

    def target_contains(self, repo, revision, target):
        assert repo == REPO
        return git(self.root, "merge-base", revision, target) == revision

    def current_base(self, repo, base):
        assert repo == REPO
        return {"trunk": self.base, "reviewed": self.head}[base]

    def pull_request_for_merge(self, repo, number):
        assert (repo, number) == (REPO, self.pr["number"])
        return self.pr


async def create_lanes(db, scenario, day, submitted):
    operator = Principal(kind="system", display_name="Fixture coordinator")
    catalog = AgentModelCatalogEntry(key=CATALOG, configured_model_alias=ALIAS, provider="fixture",
                                     publisher_key="openai", reasoning_tier=2, context_tier="medium",
                                     cost_tier="low", latency_tier="fast")
    db.add_all([operator, catalog])
    await db.flush()
    team = await provision_ready_topology(db, two_workers=False)
    worker_key = team.manifest.workers[0].actor_key
    keys = {"Consumer": team.sink.keys[worker_key], "planner": team.sink.keys[team.manifest.controller.actor_key]}
    db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
    pred = await db.get(Task, submitted["task"]["id"])
    verifier = AgentTaskAssignment(task_id=pred.id, actor_id=scenario.actors[1], purpose="verification",
                                   task_version=pred.version, state="queued")
    db.add(verifier)
    # The lanes share one subscription with a reading that was just recorded.
    account = SupplierAccount(key="fixture-subscription", name="Fixture subscription", provider="fixture",
                              kind="subscription", quota_unit="percent", created_by="person", revision=1)
    db.add(account)
    await db.flush()
    weekly = SupplierQuotaWindow(account_id=account.id, key="weekly", applies_to=[], quota_limit=100, revision=1)
    db.add(weekly)
    await db.flush()
    observed = supplier_capacity_service.utc_now()
    db.add(SupplierQuotaWindowState(window_id=weekly.id, starts_at=observed - timedelta(days=1),
                                    resets_at=observed + timedelta(days=6), used=20, estimated=0, reserved=0,
                                    last_source="measured", last_observed_at=observed, revision=1))
    lanes = []
    for rank, name in enumerate(("Consumer", "Delivery", "Independent"), start=1):
        if name == "Consumer":
            actor = team.actors[worker_key]
        else:
            profile = TeamMemberProfile(display_name=name, profile_kind="agent", assignment_modes=["execution"])
            keys[name] = f"{name}-fixture-key"
            actor = AgentActor(name=name.lower(), display_name=name, role="worker", profile=profile,
                               api_key_hash=hash_api_key(keys[name]), scopes=json.dumps(WORKER_SCOPES))
            db.add(actor)
            await db.flush()
            db.add(AgentModelBinding(actor_id=actor.id, model_catalog_id=catalog.id))
        actor.supplier_account_id = account.id
        member = TeamMember(name=name, position="Engineering", profile_id=actor.profile_id,
                            iteration_id=scenario.iterations[0], availability_percent=50)
        db.add(member)
        await db.flush()
        task = Task(title=name, project_id=scenario.projects[0], iteration_id=scenario.iterations[0],
                    assignee_id=member.id, tags=json.dumps(["agent", "cap:inspection"]), status="planned",
                    effort_hours=4, start_date=day + timedelta(days=2), end_date=day + timedelta(days=3),
                    brief={"goal": name, "scope": "Produce output", "verification": "Inspect output",
                           "acceptance_criteria": [{"id": "output", "text": "Output is available"}],
                           "routing": {"first_rung": {"catalog_key": CATALOG, "publisher_key": "openai",
                                                       "configured_model_alias": ALIAS}}})
        db.add(task)
        await db.flush()
        assignment = AgentTaskAssignment(task_id=task.id, purpose="execution", state="queued", queue_rank=rank,
                                         team_member_id=member.id, reviewer_profile_id=scenario.profile,
                                         actor_id=actor.id, task_version=task.version)
        db.add(assignment)
        await db.flush()
        lanes.append((name, actor.id, task.id, assignment.id))
    db.add(TaskDependency(task_id=lanes[0][2], depends_on_id=pred.id))
    db.add(DeliveryDependency(task_id=lanes[1][2], prerequisite_task_id=lanes[0][2], target_branch="trunk"))
    await db.commit()
    return lanes, pred.id, pred.version, keys, verifier.id


class Host:
    def __init__(self, tmp, lanes, scenario, keys, monkeypatch):
        self.keys = keys
        self.ranks = {lane[1]: rank for rank, lane in enumerate(lanes, start=1)}
        self.instance, self.host = tmp / "instance.toml", tmp / "host.toml"
        repo = tmp / "repo"
        (repo / ".workchord").mkdir()
        (repo / ".workchord/repository.toml").write_text(
            f'remote="origin"\nremote_url="{URL}"\nbase_branch="trunk"\nauthorized_stages=["execute"]\n')
        self.host.write_text(f'state_root="{tmp}/state"\nauthorized_stages=["execute"]\n'
                             '[dispatch]\nslots_argv=["cat","slots.json"]\n')
        refs = ",".join(f'{name}="DISPATCH_{name.upper()}"' for name, *_ in lanes)
        self.instance.write_text(
            f'base_url="http://localhost"\nsecret_refs={{reader="DISPATCH_READER",{refs}}}\n'
            'authorized_stages=["execute"]\nrequested_stages=["execute"]\n'
            f'[dispatch]\nproject_id={scenario.projects[0]}\niteration_id={scenario.iterations[0]}\n'
            f'repository="{REPO}"\nreader_secret_ref="reader"\nallow_early_start=true\n')
        self.slots = []
        for name, actor, *_ in lanes:
            monkeypatch.setenv("DISPATCH_" + name.upper(), keys[name])
            with self.instance.open("a") as out:
                out.write(f'[[dispatch.workers]]\nactor_id={actor}\nsecret_ref="{name}"\nslot="{name}"\n'
                          f'catalog_key="{CATALOG}"\nmodel_alias="{ALIAS}"\n')
            self.slots.append({"id": name, "actor_ids": [actor], "state": "free", "catalog_key": CATALOG,
                               "model_alias": ALIAS})
        self.tmp = tmp
        self.argv = ["dispatch", "--repository-root", str(repo), "--instance-profile", str(self.instance),
                     "--host-profile", str(self.host), "--prepare-stacks"]

    async def dispatch(self, *reasons):
        (self.tmp / "slots.json").write_text(json.dumps({"slots": self.slots}))
        assert await asyncio.to_thread(cli.main, self.argv) == 0
        ledger = json.loads((self.tmp / "state/dispatch.json").read_text())
        project = tomllib.loads(self.instance.read_text())["dispatch"]["project_id"]
        journal, = (s for s in ledger["scopes"].values() if s["scope"]["project_id"] == project)
        rows = journal["lanes"]
        assert [r["reason"] for r in rows] == list(reasons), rows
        assert journal["reservation_count"] == reasons.count("start_assigned")
        assert all(r["queue_rank"] == self.ranks[r["actor_id"]] for r in rows if "task_id" in r)
        return journal

    def share_slot(self, *names):
        policy, *workers = self.instance.read_text().split("[[dispatch.workers]]")
        by_name = {slot["id"]: (worker, slot["actor_ids"][0]) for slot, worker in zip(self.slots, workers, strict=True)}
        selected = [by_name[name][0].replace(f'slot="{name}"', 'slot="Consumer"') for name in names]
        self.instance.write_text("[[dispatch.workers]]".join([policy, *selected]))
        self.slots = [{**self.slots[0], "actor_ids": [by_name[name][1] for name in names]}]


async def submit_predecessor(scenario, provider, key):
    async with _client() as server:
        begun = await _begin_next(server, scenario, key + "-begin")
        body = {"assignment_id": begun["assignment"]["id"], "run_id": begun["run"]["id"],
                "claim_id": begun["claim_id"], "claim_generation": begun["claim_generation"],
                "expected_task_version": begun["task"]["version"], "summary": "Reviewed change",
                "evidence": {"inspection": "Reviewed result"}, "commit_url": f"{URL}/commit/{provider.head}",
                "pr_url": provider.pr["url"], "criterion_progress": [
                    {"criterion_id": "result", "criterion_revision": 1, "state": "completed", "evidence": "Inspected"}]}
        headers = _headers(scenario, key + "-submit")
        response = await server.post("/api/agent/me/work/submit", headers=headers, json=body)
        assert response.status_code == 200, response.text
        replay = await server.post("/api/agent/me/work/submit", headers=headers, json=body)
        assert replay.json() == response.json()
        return response.json()


@pytest.fixture
async def dispatch_fixture(tmp_path, delivery_store, frozen_working_day, deployed_agent_skill_release, monkeypatch):
    factory, scenario, _ = delivery_store
    provider = DispatchFixtureProvider(tmp_path / "repo")
    monkeypatch.setattr(cli, "GitHubCli", lambda **_: provider)
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", "fixture-reader-key")
    monkeypatch.setenv("DISPATCH_READER", "fixture-reader-key")
    get_settings.cache_clear()
    await _seed(factory, scenario, {"source": (frozen_working_day, frozen_working_day, (), 1, True)})
    submitted = await submit_predecessor(scenario, provider, "source")
    async with factory() as db:
        lanes, pred, version, keys, review_id = await create_lanes(db, scenario, frozen_working_day, submitted)
    host = Host(tmp_path, lanes, scenario, keys, monkeypatch)
    host.submitted, host.review_id = submitted, review_id
    loop = asyncio.get_running_loop()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as server:
        def request(req):
            assert req.url.host == "localhost"
            assert req.method == "GET" or (req.method == "POST" and req.url.path == "/api/agent/me/work/begin")
            worker_read = req.url.path.startswith(("/api/agent/me/", "/api/agent/tasks/", "/api/agent/capabilities"))
            if worker_read:
                assert req.headers["X-Agent-API-Key"] in host.keys.values() and "X-Admin-API-Key" not in req.headers
            else:
                assert req.headers["X-Admin-API-Key"] == "fixture-reader-key" and "X-Agent-API-Key" not in req.headers
            response = asyncio.run_coroutine_threadsafe(
                server.request(req.method, str(req.url), headers=req.headers, content=req.content), loop).result(10)
            return httpx.Response(response.status_code, content=response.content)
        host.request = request
        client = httpx.Client
        monkeypatch.setattr(httpx, "Client", lambda **kw: client(transport=httpx.MockTransport(lambda req: host.request(req)), **kw))
        yield host, factory, scenario, lanes, provider, pred, version, frozen_working_day
    get_settings.cache_clear()


async def test_dispatch_ordinary_dependency_named_merge_hold_and_independent_lane(dispatch_fixture):
    host, factory, scenario, lanes, provider, pred, version, today = dispatch_fixture
    a, b, c = lanes
    async with factory() as db:
        (await db.get(Task, a[2])).min_start_date = today + timedelta(days=1)
        await db.commit()
    first = await host.dispatch("min_start_future", "delivery_prerequisite_unavailable", "start_assigned")
    assert first["lanes"][2]["forecast_start"] > str(today)
    async with factory() as db:
        task = await db.get(Task, a[2])
        task.min_start_date = None
        await db.commit()
    for slot in host.slots:
        slot["state"] = "busy"
    await host.dispatch("runtime_busy", "delivery_prerequisite_unavailable", "runtime_busy")
    host.slots[0]["state"] = "free"
    await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "runtime_busy")
    async with factory() as db:
        task = await db.get(Task, a[2])
        (await db.get(AgentTaskAssignment, a[3])).state = "fulfilled"
        link = await observe(db, task, 2, status="merged", base="elsewhere")
        await db.refresh(task)
        await accept(db, task)
    host.slots[1]["state"] = "free"
    held = await host.dispatch("no_work", "delivery_merge_not_observed", "runtime_busy")
    assert "delivery_merge_not_observed" in held["lanes"][1]["blockers"]
    async with factory() as db:
        link = await db.get(ExternalLink, link.id)
        link.metadata_json = {**link.metadata_json, "base_ref": "trunk"}
        await db.commit()
    await host.dispatch("no_work", "start_assigned", "runtime_busy")


def approve_stack(host, task_id, pred, version, provider, scenario):
    submitted = host.submitted
    assessment = {"instance": "http://localhost", "repository": REPO, "branch": "reviewed",
                  "base": "trunk", "base_head": provider.base, "task_id": pred, "task_version": version, "brief_revision": submitted["task"]["brief_revision"],
                  "artifact_revision": submitted["task"]["artifact_revision"], "run_id": submitted["run"]["id"],
                  "commit_url": submitted["run"]["commit_url"], "pr_url": submitted["run"]["pr_url"],
                  "worker_actor_id": scenario.actors[0], "reviewer_actor_id": scenario.actors[1],
                  "review_assignment_id": host.review_id, "verdict": "accept"}
    artifact = host.tmp / "assessment.json"
    artifact.write_text(json.dumps(assessment))
    with host.instance.open("a") as out:
        out.write(f'[dispatch.stacks."{task_id}"]\npredecessor_id={pred}\npredecessor_version={version}\n'
                  f'repository="{REPO}"\npr_number={provider.pr["number"]}\nbase="trunk"\nbase_head="{provider.base}"\n'
                  f'branch="reviewed"\nhead="{provider.head}"\nverdict="accept"\nindependent_review="assessment.json"\n'
                  f'independent_review_sha256="{sha256(artifact.read_bytes()).hexdigest()}"\n'
                  f'worker_actor_id={scenario.actors[0]}\nreviewer_actor_id={scenario.actors[1]}\n')


async def test_stack_revision_and_stale_assignment_reconciliation(dispatch_fixture):
    host, factory, scenario, lanes, provider, pred, version, today = dispatch_fixture
    a, b, c = lanes
    approve_stack(host, a[2], pred, version, provider, scenario)
    host.slots[2]["state"] = "paused"
    expected = ("start_assigned", "delivery_prerequisite_unavailable", "runtime_paused")
    result = await host.dispatch(*expected)
    checkout = Path(result["lanes"][0]["checkout"]["path"])
    assert git(checkout, "rev-parse", "HEAD") == provider.head
    assert "..." not in git(checkout, "status", "-sb").splitlines()[0]
    assert await host.dispatch(*expected) == result
    for field in ("headRefOid", "baseRefOid"):
        original = provider.pr[field]
        provider.pr[field] = "b" * 40
        await host.dispatch("stack_provider_candidate_changed", *expected[1:])
        provider.pr[field] = original
    async with factory() as db:
        predecessor = await db.get(Task, pred)
        predecessor.version += 1
        await db.commit()
    await host.dispatch("stack_predecessor_changed", *expected[1:])
    async with factory() as db:
        predecessor = await db.get(Task, pred)
        predecessor.status = "active"
        await db.commit()
    await host.dispatch(f"dependency_{pred}_unresolved", *expected[1:])
    assert git(checkout, "rev-parse", "HEAD") == provider.head
    async with factory() as db:
        predecessor = await db.get(Task, pred)
        predecessor.status = "resolved"
        dependent = await db.get(Task, a[2])
        dependent.version += 1
        await db.commit()
    stale = (await host.dispatch("reissue_same_worker_and_reviewer", *expected[1:]))["lanes"][0]
    assert stale["next_owner"] == "pm"
    assert stale["actor_id"] == a[1] and stale["reviewer_profile_id"] == scenario.profile
    command = stale["reissue"]
    headers = {"X-Agent-API-Key": host.keys["planner"], "X-Agent-Rationale": "Restore the current assignment",
               "X-Correlation-ID": "restore-offer"}
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as server:
        retired = await server.patch(f"/api/agent/assignments/{command['cancel_assignment_id']}",
                                     headers={**headers, "Idempotency-Key": "retire-stale-offer"},
                                     json={"state": "cancelled", "expected_queue_revision": command["expected_queue_revision"]})
        assert retired.status_code == 200, retired.text
        replacement = await server.post("/api/agent/assignments",
                                        headers={**headers, "Idempotency-Key": "replace-stale-offer"},
                                        json={**command["replacement"], "expected_task_version": command["expected_task_version"]})
        assert replacement.status_code == 201, replacement.text
    async with factory() as db:
        assert (await db.get(AgentTaskAssignment, a[3])).state == "cancelled"
    # A new reviewed head gets its own checkout. Keep the interrupted one intact.
    old_head = provider.head
    git(host.tmp / "repo", "commit", "--allow-empty", "-qm", "Revised deliverable")
    provider.head = git(host.tmp / "repo", "rev-parse", "HEAD")
    earlier_pr = provider.pr.copy()
    provider.pr.update(headRefOid=provider.head, number=2, url=f"{URL}/pull/2")
    async with factory() as db:
        predecessor = await db.get(Task, pred)
        predecessor.status = "planned"
        db.add(AgentTaskAssignment(task_id=pred, actor_id=scenario.actors[0], purpose="execution",
                                   task_version=predecessor.version, state="queued"))
        await db.commit()
    host.submitted = await submit_predecessor(scenario, provider, "revised")
    revised_version = host.submitted["task"]["version"]
    async with factory() as db:
        (await db.get(AgentTaskAssignment, host.review_id)).state = "cancelled"
        review = AgentTaskAssignment(task_id=pred, actor_id=scenario.actors[1], purpose="verification",
                                     task_version=revised_version, state="queued")
        db.add(review)
        await db.commit()
        host.review_id = review.id
    # Both historical URLs remain visible, and the old provider identity still
    # matches. Only the new artifact revision came from the current submission.
    async with _client() as server:
        detail = (await server.get(f"/api/tasks/{pred}", headers={"X-Admin-API-Key": "fixture-reader-key"})).json()
    assert {earlier_pr["url"], f"{URL}/commit/{old_head}"} <= {e["url"] for e in detail["external_links"]}
    new_head, new_pr = provider.head, provider.pr
    provider.head, provider.pr = old_head, earlier_pr
    host.instance.write_text(host.instance.read_text().replace(f"predecessor_version={version}",
                                                              f"predecessor_version={revised_version}"))
    await host.dispatch("stack_submission_changed", "reissue_same_worker_and_reviewer", "runtime_paused")
    provider.head, provider.pr = new_head, new_pr
    host.instance.write_text(host.instance.read_text().split("[dispatch.stacks.")[0])
    approve_stack(host, a[2], pred, revised_version, provider, scenario)
    current = await host.dispatch("start_assigned", "reissue_same_worker_and_reviewer", "runtime_paused")
    new_checkout = Path(current["lanes"][0]["checkout"]["path"])
    assert git(new_checkout, "rev-parse", "HEAD") == provider.head
    assert new_checkout != checkout and git(checkout, "rev-parse", "HEAD") == old_head
    assert current["lanes"][0]["assignment_id"] != stale["assignment_id"]
    assert any(snapshot[0] == stale for snapshot in current["history"])


async def test_cross_project_commitments_and_shared_runtime_rank(dispatch_fixture):
    host, factory, scenario, lanes, provider, pred, version, today = dispatch_fixture
    first, _, independent = lanes
    async with factory() as db:
        # The same agent has an allocation and a saved commitment in a second project.
        profile = (await db.get(AgentActor, first[1])).profile_id
        member = TeamMember(name="Shared allocation", position="Engineering", profile_id=profile,
                            iteration_id=scenario.iterations[1], availability_percent=50)
        db.add(member)
        await db.flush()
        foreign = await db.get(Task, scenario.tasks["other_project"])
        foreign.assignee_id = member.id
        foreign.baseline_start_date = foreign.baseline_end_date = today
        foreign.effort_hours = 16
        await db.commit()
    held = (await host.dispatch("committed_capacity_exceeded", "delivery_prerequisite_unavailable",
                                "start_assigned"))["lanes"][0]
    detail = held["capacity_hold"]
    assert detail["profile_id"] == profile and detail["dates"] == [today.isoformat()]
    assert detail["committed_effort_hours"] > detail["productive_hours"]
    assert scenario.iterations[1] in {row["iteration_id"] for row in detail["iterations"]}
    assert scenario.tasks["other_project"] in {row["task_id"] for row in detail["tasks"]}
    async with factory() as db:
        (await db.get(Task, scenario.tasks["other_project"])).status = "closed"
        await db.commit()
    result = await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    assert result["lanes"][0]["capacity"]["committed_effort_hours"] == 0
    # Two registered actors can share a physical model slot.
    host.instance.write_text(host.instance.read_text().replace('slot="Independent"', 'slot="Consumer"'))
    host.slots[0]["actor_ids"].append(independent[1])
    await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "capacity_reserved")
    host.instance.write_text(host.instance.read_text().replace("allow_early_start=true", "allow_early_start=false"))
    await host.dispatch("early_start_authorization_required", "delivery_prerequisite_unavailable",
                        "early_start_authorization_required")
    host.slots[0]["model_alias"] = "gpt-other"
    host.instance.write_text(host.instance.read_text().replace("allow_early_start=false", "allow_early_start=true"))
    await host.dispatch("runtime_binding_incompatible", "delivery_prerequisite_unavailable", "runtime_binding_incompatible")


async def test_shared_allocation_overflow_without_commitments_keeps_allocation_hold(dispatch_fixture):
    host, factory, scenario, lanes, provider, pred, version, today = dispatch_fixture
    first, _, _ = lanes
    async with factory() as db:
        # A second full-time row for the same profile allocates beyond the day; it commits no work.
        profile = (await db.get(AgentActor, first[1])).profile_id
        db.add(TeamMember(name="Shared allocation", position="Engineering", profile_id=profile,
                          iteration_id=scenario.iterations[1], availability_percent=100))
        await db.commit()
    held = (await host.dispatch("shared_capacity_overallocated", "delivery_prerequisite_unavailable",
                                "start_assigned"))["lanes"][0]
    assert "capacity_hold" not in held


async def test_host_begins_reserved_stack_and_reconciles_paused_checkout(dispatch_fixture):
    host, factory, scenario, lanes, provider, pred, version, today = dispatch_fixture
    a, _, _ = lanes
    approve_stack(host, a[2], pred, version, provider, scenario)
    expected = ("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = (await host.dispatch(*expected))["lanes"][0]
    assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 0
    assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 0
    host.slots[0]["state"] = "paused"
    after_begin = ("reissue_same_worker_and_reviewer", "start_assigned")
    current = await host.dispatch("resume", *after_begin)
    assert current["lanes"][0]["runtime_state"] == "paused" and current["lanes"][0]["status"] == "held"
    provider.pr["headRefOid"] = "e" * 40
    current = await host.dispatch("stack_provider_candidate_changed", *after_begin)
    assert current["lanes"][0]["checkout"] == row["checkout"]


async def test_supplier_evidence_holds_a_lane_until_it_is_refreshed(dispatch_fixture, capsys):
    host, factory, _, lanes, *_ = dispatch_fixture
    blocked = "delivery_prerequisite_unavailable"

    async def reading(**values):
        async with factory() as db:
            await db.execute(update(SupplierQuotaWindowState).values(**values))
            await db.commit()

    fresh = supplier_capacity_service.utc_now()
    issued = await host.dispatch("start_assigned", blocked, "start_assigned")
    assert issued["lanes"][0]["quota_observation"]["state"] == "current"
    await reading(last_observed_at=fresh - timedelta(hours=25))
    # The reservation made on the old evidence cannot be used either.
    await invoke([*host.argv, "--consume", issued["lanes"][0]["handoff_id"]], capsys, hold="supplier_reading_required")
    held = await host.dispatch("supplier_reading_required", blocked, "supplier_reading_required")
    row = held["lanes"][0]
    assert (row["next_owner"], row["quota_observation"]["state"], row["quota_observation"]["next_action"]) == (
        "worker", "expired", "report_reading")
    assert "quota-check --report" in row["corrective_action"]
    # The same hold is one journal entry, however often the host polls.
    assert await host.dispatch("supplier_reading_required", blocked, "supplier_reading_required") == held

    # Approved free local work keeps running without any reading.
    async with factory() as db:
        await db.execute(update(AgentModelCatalogEntry).values(local_first=True))
        await db.execute(update(AgentActor).where(AgentActor.id == lanes[2][1]).values(quota_free_local=True))
        await db.commit()
    local = await host.dispatch("supplier_source_unavailable", blocked, "start_assigned")
    assert local["lanes"][0]["next_owner"] == "operator"
    assert local["lanes"][2]["quota_observation"]["state"] == "not_applicable"
    async with factory() as db:
        await db.execute(update(AgentModelCatalogEntry).values(local_first=False))
        await db.execute(update(AgentActor).values(quota_free_local=False))
        await db.commit()
    await reading(last_observed_at=fresh)
    await host.dispatch("start_assigned", blocked, "start_assigned")


async def test_overlapping_coordinators_share_a_host_slot(dispatch_fixture):
    host, factory, scenario, lanes, _, _, _, today = dispatch_fixture
    first, _, other = lanes
    async with factory() as db:
        task = await db.get(Task, other[2])
        member = await db.get(TeamMember, task.assignee_id)
        task.project_id = scenario.projects[1]
        task.iteration_id = member.iteration_id = scenario.iterations[1]
        await db.commit()
    first_scope = host.instance.read_text().replace('slot="Independent"', 'slot="Consumer"')
    second_scope = first_scope.replace(f"project_id={scenario.projects[0]}", f"project_id={scenario.projects[1]}").replace(
        f"iteration_id={scenario.iterations[0]}", f"iteration_id={scenario.iterations[1]}")
    host.slots[0]["actor_ids"].append(other[1])
    host.instance.write_text(first_scope)
    await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "outside_iteration")
    host.instance.write_text(second_scope)
    await host.dispatch("outside_iteration", "outside_iteration", "capacity_reserved")
    async with factory() as db:
        (await db.get(Task, first[2])).min_start_date = today + timedelta(days=1)
        await db.commit()
    host.instance.write_text(first_scope)
    await host.dispatch("min_start_future", "delivery_prerequisite_unavailable", "outside_iteration")
    host.instance.write_text(second_scope)
    await host.dispatch("outside_iteration", "outside_iteration", "start_assigned")
    ledger = host.tmp / "state/dispatch.json"
    before = ledger.read_bytes()
    with cli._journal_lock(ledger):
        assert await asyncio.to_thread(cli.main, host.argv) == 2
    assert ledger.read_bytes() == before


async def test_host_slot_taken_during_provider_read(dispatch_fixture, monkeypatch):
    host, _, _, _, provider, _, _, _ = dispatch_fixture
    original = provider.current_base

    def read_ref(repo, ref):
        host.slots[0]["state"] = "busy"
        (host.tmp / "slots.json").write_text(json.dumps({"slots": host.slots}))
        return original(repo, ref)

    monkeypatch.setattr(provider, "current_base", read_ref)
    result = await host.dispatch("runtime_busy", "delivery_prerequisite_unavailable", "start_assigned")
    assert "handoff_id" not in result["lanes"][0]


async def test_enforced_binding_consumes_the_selected_revision(dispatch_fixture, monkeypatch, capsys):
    host, factory, _, lanes, *_ = dispatch_fixture
    _, actor, task_id, assignment_id = lanes[0]
    monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "enforced")
    get_settings.cache_clear()
    async with factory() as db:
        model = await db.scalar(select(AgentModelCatalogEntry).where(AgentModelCatalogEntry.key == CATALOG))
        binding = await db.scalar(select(AgentModelBinding).where(
            AgentModelBinding.actor_id == actor, AgentModelBinding.model_catalog_id == model.id))
        assignment = await db.get(AgentTaskAssignment, assignment_id)
        assignment.model_binding_id, assignment.model_binding_revision = binding.id, binding.revision
        assignment.routing_snapshot = json.dumps({
            "schema_version": "routing-decision-snapshot-v1", "model_binding_id": binding.id,
            "model_binding_revision": binding.revision, "actor_id": actor, "model_catalog_id": model.id,
            "model_catalog_key": model.key, "model_catalog_revision": model.revision, "configured_model_alias": ALIAS})
        await db.commit()
    async with _client() as server:
        work = (await server.get("/api/agent/me/work", headers={"X-Agent-API-Key": host.keys["Consumer"]})).json()
        assert work["state"] == "start_assigned"
        assert work["next"]["assignment"]["model_binding_status"] == "unresolved"
    offered = await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = offered["lanes"][0]
    assert row["begin"] == {"assignment_id": assignment_id, "queue_revision": work["queue_revision"],
                            "model_binding_id": binding.id, "model_binding_revision": binding.revision,
                            "resolved_model_id": ALIAS}
    async with factory() as db:
        changed = await db.get(AgentModelCatalogEntry, model.id)
        changed.revision += 1
        await db.commit()
    await host.dispatch("model_binding_changed", "delivery_prerequisite_unavailable", "start_assigned")
    async with factory() as db:
        (await db.get(AgentModelCatalogEntry, model.id)).revision = model.revision
        await db.commit()
    await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    command = str(Path(sys.executable).parent / "workchord-iteration")
    monkeypatch.setattr(sys, "argv", [command, *host.argv, "--consume", row["handoff_id"]])
    capsys.readouterr()
    with pytest.raises(SystemExit) as started:
        await asyncio.to_thread(runpy.run_path, command, run_name="__main__")
    assert started.value.code == 0
    begun = json.loads(capsys.readouterr().out)["begin_receipt"]
    assert begun["task"]["id"] == task_id
    assert (begun["run"]["model_binding_id"], begun["run"]["resolved_model_id"]) == (binding.id, ALIAS)


async def test_announced_window_withdraws_issued_reservation(dispatch_fixture):
    from tests.test_maintenance_window import _window_body

    host, _, _, lanes, *_ = dispatch_fixture
    offered = await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = offered["lanes"][0]
    headers = {"X-Admin-API-Key": "fixture-reader-key"}
    async with _client() as server:
        announced = await server.post("/api/maintenance-windows", headers=headers, json=_window_body())
        assert announced.status_code == 201, announced.text
        assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 2
        held = await host.dispatch("maintenance_window_admission_closed", "delivery_prerequisite_unavailable",
                                   "maintenance_window_admission_closed")
        assert held["reservation_count"] == 0 and held["lanes"][0]["assignment_id"] == lanes[0][3]
        refused = await server.post("/api/agent/me/work/begin", json=row["begin"],
                                    headers={"X-Agent-API-Key": host.keys["Consumer"], "Idempotency-Key": "during-window"})
        assert refused.status_code == 409 and refused.json()["detail"]["code"] == held["lanes"][0]["reason"]
        closed = await server.post(f"/api/maintenance-windows/{announced.json()['id']}/cancel", headers=headers, json={})
        assert closed.status_code == 200, closed.text
    await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")


async def test_server_authorized_older_assignment_keeps_its_rank(dispatch_fixture):
    from app.services.execution_planning_window import authority_stamp, make_window
    from app.models.agent import TaskEvent

    host, factory, _, lanes, *_ = dispatch_fixture
    _, actor, task_id, assignment_id = lanes[0]
    async with factory() as db:
        task = await db.get(Task, task_id)
        assignment = await db.get(AgentTaskAssignment, assignment_id)
        assignment.assigned_by_actor_id = await db.scalar(select(AgentActor.id).where(AgentActor.role == "pm"))
        original = task.version
        task.version += 1
        window = make_window(task, original, [assignment], evidence={})
        stamp = await authority_stamp(db, task, assignment)
        assert stamp
        task.execution_planning_window = {**window, "authority": {str(assignment_id): stamp}}
        db.add(TaskEvent(task_id=task_id, event_type="agent.planning_window_reconciled", actor_type="system",
                         payload=json.dumps({"applied": True})))
        await db.commit()
    row = (await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned"))["lanes"][0]
    assert row["assignment_version"] == original < row["task_version"] and row["assignment_id"] == assignment_id
    assert "reissue" not in row
    assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 0


async def test_equivalent_origins_share_reservations_and_legacy_history(dispatch_fixture):
    from app.cli.iteration_ci import digest

    host, *_ = dispatch_fixture
    expected = ("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    original = await host.dispatch(*expected)
    path = host.tmp / "state/dispatch.json"
    ledger = json.loads(path.read_text())
    previous, = ledger["scopes"].values()
    previous["scope"]["instance"] += "/"
    path.write_text(json.dumps({"scopes": {digest(previous["scope"]): previous}}))
    host.slots.append({**host.slots[0], "id": "spare"})
    host.instance.write_text(host.instance.read_text().replace('slot="Consumer"', 'slot="spare"')
                             .replace('http://localhost"', 'http://LOCALHOST:80/"'))
    updated = await host.dispatch(*expected)
    assert updated["lanes"][0]["slot"] == "spare" and updated["history"][-1] == original["lanes"]
    scopes = json.loads(path.read_text())["scopes"]
    assert len(scopes) == 1 and updated["scope"]["instance"] == "http://localhost"
    assert len({r["task_id"] for r in updated["lanes"] if r["status"] == "reserved"}) == 2
    repo_profile = host.tmp / "repo/.workchord/repository.toml"
    repo_profile.write_text(repo_profile.read_text().replace('base_branch="trunk"', 'base_branch="reviewed"'))
    host.instance.write_text(host.instance.read_text().replace('slot="spare"', 'slot="Consumer"'))
    assert await asyncio.to_thread(cli.main, host.argv) == 0
    scopes = json.loads(path.read_text())["scopes"].values()
    other, = (j for j in scopes if j["scope"]["base"] == "reviewed")
    assert other["lanes"][0]["reason"] == "capacity_reserved"
    assert sum(j["reservation_count"] for j in scopes) == 2


async def test_stack_consumption_rechecks_provider_and_review(dispatch_fixture):
    host, _, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    approve_stack(host, lanes[0][2], pred, version, provider, scenario)
    expected = ("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = (await host.dispatch(*expected))["lanes"][0]
    checkout = Path(row["checkout"]["path"])
    provider.pr["headRefOid"] = "c" * 40
    assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 2
    held = await host.dispatch("stack_provider_candidate_changed", *expected[1:])
    assert held["lanes"][0]["queue_rank"] == row["queue_rank"] and held["reservation_count"] == 1
    assert git(checkout, "rev-parse", "HEAD") == row["source"]["head"]
    provider.pr["headRefOid"] = provider.head
    artifact = host.tmp / "assessment.json"
    original = artifact.read_bytes()
    artifact.write_bytes(original.replace(b'"accept"', b'"reject"'))
    await host.dispatch("stack_review_changed", *expected[1:])
    assessment = json.loads(original)
    assessment["review_assignment_id"] = row["assignment_id"]
    artifact.write_text(json.dumps(assessment))
    host.instance.write_text(host.instance.read_text().replace(sha256(original).hexdigest(),
                                                               sha256(artifact.read_bytes()).hexdigest()))
    await host.dispatch("stack_reviewer_changed", *expected[1:])


def move_predecessor_during_provider_read(factory, pred, provider, monkeypatch):
    loop = asyncio.get_running_loop()
    original = provider.target_contains

    async def revise():
        async with factory() as db:
            (await db.get(Task, pred)).version += 1
            await db.commit()

    def move_during_read(*args):
        monkeypatch.setattr(provider, "target_contains", original)
        asyncio.run_coroutine_threadsafe(revise(), loop).result(10)
        return original(*args)

    monkeypatch.setattr(provider, "target_contains", move_during_read)


async def test_predecessor_moves_during_provider_reconciliation(dispatch_fixture, monkeypatch):
    host, factory, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    approve_stack(host, lanes[0][2], pred, version, provider, scenario)
    initial = await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = initial["lanes"][0]
    move_predecessor_during_provider_read(factory, pred, provider, monkeypatch)
    held = await host.dispatch("stack_predecessor_changed", "delivery_prerequisite_unavailable", "start_assigned")
    assert held["lanes"][0]["queue_rank"] == row["queue_rank"] and "handoff_id" not in held["lanes"][0]
    assert git(Path(row["checkout"]["path"]), "rev-parse", "HEAD") == provider.head


async def test_lost_begin_response_recovers_same_live_run(dispatch_fixture, monkeypatch, capsys):
    host, _, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    approve_stack(host, lanes[0][2], pred, version, provider, scenario)
    row = (await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned"))["lanes"][0]
    worker_type = cli.WorkChordClient
    original = worker_type.__init__
    requests = []

    def with_lost_response(worker, *args, **kwargs):
        original(worker, *args, **kwargs)
        post = worker.client.post

        def delivered(*args, **kwargs):
            response = post(*args, **kwargs)
            assert response.status_code == 200
            requests.append((kwargs["headers"], kwargs["json"], response.json()["run"]["id"]))
            if len(requests) == 1:
                raise httpx.ReadTimeout("fixture lost begin response")
            return response
        worker.client.post = delivered

    monkeypatch.setattr(worker_type, "__init__", with_lost_response)
    command = [*host.argv, "--consume", row["handoff_id"]]
    assert await asyncio.to_thread(cli.main, command) == 2
    assert "begin_outcome_unknown" in capsys.readouterr().err
    assert await asyncio.to_thread(cli.main, command) == 0
    receipt = json.loads(capsys.readouterr().out)["begin_receipt"]
    assert len(requests) == 2 and requests[0] == requests[1]
    async with _client() as server:
        runs = await server.get("/api/agent/me/runs", headers={"X-Agent-API-Key": host.keys["Consumer"]})
        assert [r["id"] for r in runs.json() if r["assignment_id"] == row["assignment_id"]] == [receipt["run"]["id"]]
    assert receipt["claim_id"] not in (host.tmp / "state/dispatch.json").read_text()


async def test_provider_changes_while_atomic_begin_is_in_flight(dispatch_fixture, monkeypatch, capsys):
    host, _, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    approve_stack(host, lanes[0][2], pred, version, provider, scenario)
    row = (await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned"))["lanes"][0]
    original = cli.WorkChordClient.__init__

    def with_ref_change(worker, *args, **kwargs):
        original(worker, *args, **kwargs)
        post = worker.client.post

        def delivered(*args, **kwargs):
            response = post(*args, **kwargs)
            assert response.status_code == 200
            provider.pr["headRefOid"] = "d" * 40
            return response
        worker.client.post = delivered

    monkeypatch.setattr(cli.WorkChordClient, "__init__", with_ref_change)
    capsys.readouterr()
    assert await asyncio.to_thread(cli.main, [*host.argv, "--consume", row["handoff_id"]]) == 2
    captured = capsys.readouterr()
    assert not captured.out and "stack_provider_candidate_changed" in captured.err
    scope, = json.loads((host.tmp / "state/dispatch.json").read_text())["scopes"].values()
    held = scope["lanes"][0]
    assert held["status"] == "held" and held["reason"] == "stack_provider_candidate_changed"
    assert held["queue_rank"] == row["queue_rank"] and held["checkout"] == row["checkout"]
    async with _client() as server:
        runs = (await server.get("/api/agent/me/runs", headers={"X-Agent-API-Key": host.keys["Consumer"]})).json()
    assert [r["id"] for r in runs if r["status"] == "running"] == [held["run_id"]]


async def test_shared_slot_passes_to_next_worker_after_stack_drift(dispatch_fixture, monkeypatch):
    host, factory, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    consumer, _, independent = lanes
    host.share_slot("Independent", "Consumer")
    approve_stack(host, consumer[2], pred, version, provider, scenario)
    move_predecessor_during_provider_read(factory, pred, provider, monkeypatch)
    result = await host.dispatch("start_assigned", "stack_predecessor_changed")
    owner, withdrawn = result["lanes"]
    assert (owner["actor_id"], owner["assignment_id"], owner["queue_rank"]) == (independent[1], independent[3], 3)
    assert owner["status"] == "reserved" and owner["slot"] == "Consumer"
    assert withdrawn["status"] == "held" and not {"begin", "handoff_id"}.intersection(withdrawn)


async def remove_delivery_prerequisite(factory, task_id):
    async with factory() as db:
        edge = await db.scalar(select(DeliveryDependency).where(DeliveryDependency.task_id == task_id))
        await db.delete(edge)
        await db.commit()


@pytest.mark.parametrize("closed_reads", [1, 2, 3])
async def test_shared_slot_rechecks_admission_in_queue_order(dispatch_fixture, monkeypatch, closed_reads):
    from tests.test_maintenance_window import _window_body

    host, factory, _, lanes, *_ = dispatch_fixture
    host.share_slot("Independent", "Delivery", "Consumer")
    await remove_delivery_prerequisite(factory, lanes[1][2])
    headers = {"X-Admin-API-Key": "fixture-reader-key"}
    loop = asyncio.get_running_loop()
    reads = []
    get = cli.WorkChordClient.get
    async with _client() as server:
        window = await server.post("/api/maintenance-windows", headers=headers, json=_window_body())
        assert window.status_code == 201

        def read(worker, path):
            result = get(worker, path)
            if path == "/agent/me/maintenance-windows/current":
                reads.append(worker.client.headers["X-Agent-API-Key"])
                assert len(reads) <= len(lanes)
                if len(reads) == closed_reads:
                    cancel = server.post(f"/api/maintenance-windows/{window.json()['id']}/cancel", headers=headers, json={})
                    assert asyncio.run_coroutine_threadsafe(cancel, loop).result(10).status_code == 200
            return result

        monkeypatch.setattr(cli.WorkChordClient, "get", read)
        reasons = ["maintenance_window_admission_closed"] * closed_reads
        if closed_reads < len(lanes):
            reasons += ["start_assigned"] + ["capacity_reserved"] * (len(lanes) - closed_reads - 1)
        result = await host.dispatch(*reversed(reasons))

    assert reads == [host.keys[name] for name, *_ in lanes[:closed_reads + 1]]
    owners = [(r["actor_id"], r["assignment_id"], r["queue_rank"]) for r in result["lanes"] if r["status"] == "reserved"]
    if closed_reads == len(lanes):
        assert owners == []
    else:
        _, actor, _, assignment = lanes[closed_reads]
        assert owners == [(actor, assignment, closed_reads + 1)]
    assert all(not {"begin", "handoff_id"}.intersection(r) for r in result["lanes"] if r["status"] == "held")


async def test_reassignment_rechecks_the_other_reserved_stack(dispatch_fixture, monkeypatch):
    host, factory, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    consumer, delivery, independent = lanes
    await remove_delivery_prerequisite(factory, delivery[2])
    approve_stack(host, consumer[2], pred, version, provider, scenario)
    host.instance.write_text(host.instance.read_text().replace('slot="Independent"', 'slot="Delivery"'))
    host.slots[1]["actor_ids"].append(independent[1])
    get = cli.WorkChordClient.get

    def read(worker, path):
        if (path == "/agent/me/maintenance-windows/current"
                and worker.client.headers["X-Agent-API-Key"] == host.keys["Delivery"]):
            provider.pr["headRefOid"] = "d" * 40
            raise httpx.ReadTimeout("admission read interrupted")
        return get(worker, path)

    monkeypatch.setattr(cli.WorkChordClient, "get", read)
    result = await host.dispatch("stack_provider_candidate_changed", "dispatch_input_unavailable", "start_assigned")
    stale, _, owner = result["lanes"]
    assert not {"begin", "handoff_id"}.intersection(stale)
    assert (owner["actor_id"], owner["slot"], owner["queue_rank"]) == (independent[1], "Delivery", 3)


@pytest.fixture
async def shared_projects(dispatch_fixture):
    host, factory, scenario, lanes, *_ = dispatch_fixture
    await remove_delivery_prerequisite(factory, lanes[1][2])
    async with factory() as db:
        task = await db.get(Task, lanes[2][2])
        member = await db.get(TeamMember, task.assignee_id)
        task.project_id = scenario.projects[1]
        task.iteration_id = member.iteration_id = scenario.iterations[1]
        await db.commit()
    host.share_slot("Consumer", "Delivery", "Independent")
    prefix, owner, sibling, contender = host.instance.read_text().split("[[dispatch.workers]]")
    def profile(header, *workers):
        return "[[dispatch.workers]]".join([header, *workers])
    host.instance.write_text(profile(prefix, owner))
    host.with_sibling = profile(prefix, owner, sibling)
    other = host.tmp / "other.toml"
    other.write_text(profile(prefix.replace(f"project_id={scenario.projects[0]}", f"project_id={scenario.projects[1]}")
                             .replace(f"iteration_id={scenario.iterations[0]}", f"iteration_id={scenario.iterations[1]}"),
                             contender))
    root = host.tmp / "other-repo"
    git(host.tmp, "clone", "-q", "--local", str(host.tmp / "repo"), str(root))
    git(root, "remote", "set-url", "origin", URL)
    (root / ".workchord").mkdir()
    (root / ".workchord/repository.toml").write_bytes((host.tmp / "repo/.workchord/repository.toml").read_bytes())
    host.other = [*host.argv]
    host.other[host.other.index("--repository-root") + 1] = str(root)
    host.other[host.other.index("--instance-profile") + 1] = str(other)
    host.journal = host.tmp / "state/dispatch.json"
    host.inventory = host.tmp / "slots.json"
    host.inventory.write_text(json.dumps({"slots": host.slots}))
    return host


async def invoke(argv, capsys, *, hold=None):
    capsys.readouterr()
    code = await asyncio.to_thread(cli.main, argv)
    output = capsys.readouterr()
    if hold:
        assert code == 2 and hold in output.err and not output.out
    else:
        assert code == 0, output.err
        return json.loads(output.out)


async def excluded(host, capsys, reason="capacity_reserved"):
    result = await invoke(host.other, capsys)
    assert result["reservation_count"] == 0
    lane, = result["lanes"]
    assert lane["reason"] == reason and "handoff_id" not in lane


def intercept_begin(host, monkeypatch, handle):
    send = host.request
    def request(req):
        if req.url.path == "/api/agent/me/work/begin":
            return handle(req, send)
        return send(req)
    monkeypatch.setattr(host, "request", request)


def dispatch_child(argv, pipe, base):
    # All HTTP is carried over the pipe to the parent's disposable ASGI app.
    def send(req):
        pipe.send(("request", req.method, str(req.url), dict(req.headers), req.content))
        status, content = pipe.recv()
        return httpx.Response(status, content=content)

    out, err = StringIO(), StringIO()
    client = httpx.Client
    with pytest.MonkeyPatch.context() as patch, redirect_stdout(out), redirect_stderr(err):
        patch.setattr(httpx, "Client", lambda **kw: client(transport=httpx.MockTransport(send), **kw))
        patch.setattr(cli, "GitHubCli", lambda **kw: SimpleNamespace(current_base=lambda *_: base))
        code = cli.main(argv)
    pipe.send(("exit", code, out.getvalue(), err.getvalue()))
    pipe.close()


@contextmanager
def dispatch_process(argv, base):
    ctx = multiprocessing.get_context("spawn")
    parent, child = ctx.Pipe()
    process = ctx.Process(target=dispatch_child, args=(argv, child, base))
    process.start()
    child.close()
    try:
        yield parent
    finally:
        if process.is_alive():
            process.terminate()
        process.join(10)
        parent.close()
        assert not process.is_alive()
        process.close()


async def pump(host, pipe, *, stop_at_begin=False):
    while True:
        assert await asyncio.to_thread(pipe.poll, 30)
        event, *args = pipe.recv()
        if event == "exit":
            return args
        method, url, headers, body = args
        req = httpx.Request(method, url, headers=headers, content=body)
        if stop_at_begin and method == "POST":
            assert req.url.path == "/api/agent/me/work/begin"
            return req
        response = await asyncio.to_thread(host.request, req)
        pipe.send((response.status_code, response.content))


@pytest.mark.parametrize("delivered", [False, True], ids=["before-delivery", "after-commit"])
async def test_shared_slot_retains_pending_begin_across_restart(shared_projects, capsys, delivered, record_property):
    host = shared_projects
    host.instance.write_text(host.with_sibling)
    row = (await host.dispatch("start_assigned", "capacity_reserved"))["lanes"][0]
    key = row["handoff_id"]
    command = [*host.argv, "--consume", key]
    base = row["source"]["head"]
    with dispatch_process(command, base) as first:
        req = await pump(host, first, stop_at_begin=True)
        assert req.headers["Idempotency-Key"] == key and json.loads(req.content) == row["begin"]
        assert req.headers["X-Agent-API-Key"] == host.keys["Consumer"]
        committed = None
        if delivered:
            response = await asyncio.to_thread(host.request, req)
            assert response.status_code == 200
            committed = response.json()
        before = host.journal.read_bytes()
        scope, = json.loads(before)["scopes"].values()
        assert scope["begin_attempts"][key]["begin"] == row["begin"]
        # Both processes enter while the original is stopped at the HTTP boundary.
        with dispatch_process(host.other, base) as other, dispatch_process(command, base) as replacement:
            for code, output, error in await asyncio.gather(pump(host, other), pump(host, replacement)):
                assert code == 2 and not output and "journal is busy" in error
        assert host.journal.read_bytes() == before
    # The dead process left no receipt. Both scopes refresh with a free probe.
    await excluded(host, capsys)
    await host.dispatch("resume" if delivered else "begin_outcome_unknown", "capacity_reserved")
    with dispatch_process(command, base) as replacement:
        replay = await pump(host, replacement, stop_at_begin=True)
        assert replay.content == req.content and replay.headers == req.headers
        response = await asyncio.to_thread(host.request, replay)
        replacement.send((response.status_code, response.content))
        code, output, error = await pump(host, replacement)
        assert code == 0, error
        receipt = json.loads(output)["begin_receipt"]
    if delivered:
        assert receipt == committed
    await excluded(host, capsys)
    async with _client() as server:
        runs = (await server.get("/api/agent/me/runs", headers={"X-Agent-API-Key": host.keys["Consumer"]})).json()
    assert [r["id"] for r in runs if r["assignment_id"] == row["assignment_id"]] == [receipt["run"]["id"]]
    assert receipt["claim_id"] not in host.journal.read_text()
    record_property("ownership", json.dumps({"delivered_before_exit": delivered, "slot": row["slot"],
        "actor": row["actor_id"], "assignment": row["assignment_id"], "rank": row["queue_rank"],
        "run_ids": [receipt["run"]["id"]], "handoff": key, "overlapping_processes_held": 2}))


@pytest.mark.parametrize("drift", [False, True], ids=["launch-pending", "stack-withheld"])
async def test_shared_slot_retains_confirmed_begin_until_host_handoff(shared_projects, dispatch_fixture, capsys,
                                                                      monkeypatch, drift, record_property):
    host = shared_projects
    _, _, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    approve_stack(host, lanes[0][2], pred, version, provider, scenario)
    row, = (await host.dispatch("start_assigned"))["lanes"]
    command = [*host.argv, "--consume", row["handoff_id"]]
    if drift:
        def change(req, send):
            response = send(req)
            provider.pr["headRefOid"] = "d" * 40
            return response
        intercept_begin(host, monkeypatch, change)
    receipt = await invoke(command, capsys, hold="stack_provider_candidate_changed" if drift else None)
    await excluded(host, capsys)
    refresh = await host.dispatch("stack_provider_candidate_changed" if drift else "resume")
    assert refresh["lanes"][0]["run_id"] == refresh["begin_attempts"][row["handoff_id"]]["run_id"]
    await excluded(host, capsys)
    if drift:
        await invoke(command, capsys, hold="stack_provider_candidate_changed")
    else:
        assert (await invoke(command, capsys))["begin_receipt"] == receipt["begin_receipt"]
    for state in ("busy", "paused"):
        host.slots[0]["state"] = state
        host.inventory.write_text(json.dumps({"slots": host.slots}))
        await excluded(host, capsys, "runtime_" + state)
    record_property("ownership", json.dumps({"slot": row["slot"], "assignment": row["assignment_id"],
        "run": refresh["lanes"][0]["run_id"], "refresh_reason": refresh["lanes"][0]["reason"],
        "launch_receipt": bool(receipt), "contender_reservations": 0}))



@pytest.mark.parametrize("other_begun", [False, True], ids=["reservation", "begun"])
async def test_begin_replay_withholds_receipt_when_another_scope_owns_slot(shared_projects, monkeypatch, capsys,
                                                                          other_begun, record_property):
    host = shared_projects
    # Record the two sides of the collision with real, isolated WorkChord
    # operations, then join them in the shape written by the old dispatcher.
    other, = (await invoke(host.other, capsys))["lanes"]
    if other_begun:
        await invoke([*host.other, "--consume", other["handoff_id"]], capsys)
    foreign = json.loads(host.journal.read_bytes())["scopes"]
    if other_begun:
        # The older format stored the run ID on the begun lane only.
        journal, = foreign.values()
        del journal["begin_attempts"][other["handoff_id"]]["run_id"]
    host.journal.unlink()
    row, = (await host.dispatch("start_assigned"))["lanes"]
    def lost(req, send):
        assert send(req).status_code == 200
        raise httpx.ReadTimeout("response lost")
    with monkeypatch.context() as patch:
        intercept_begin(host, patch, lost)
        await invoke([*host.argv, "--consume", row["handoff_id"]], capsys, hold="begin_outcome_unknown")
    ledger = json.loads(host.journal.read_bytes())
    ledger["scopes"].update(foreign)
    host.journal.write_text(json.dumps(ledger))
    def unexpected(*_):
        pytest.fail("conflicting slot owner must prevent POST")
    intercept_begin(host, monkeypatch, unexpected)
    await invoke([*host.argv, "--consume", row["handoff_id"]], capsys, hold="capacity_reserved")
    await invoke([*host.other, "--consume", other["handoff_id"]], capsys, hold="capacity_reserved")
    record_property("ownership", json.dumps({"slot": row["slot"], "assignment": row["assignment_id"],
        "conflicting_assignment": other["assignment_id"], "conflicting_status": "begun" if other_begun else "reserved",
        "collision_replay_posts": 0, "collision_launch_receipts": 0}))


@pytest.mark.parametrize("outcome", ["refused", "terminal", "lost-then-terminal"])
async def test_shared_slot_releases_resolved_begin_at_original_contender_rank(shared_projects, dispatch_fixture, capsys,
                                                                             monkeypatch, outcome, record_property):
    from tests.test_maintenance_window import _window_body

    host = shared_projects
    _, _, _, lanes, *_ = dispatch_fixture
    row, = (await host.dispatch("start_assigned"))["lanes"]
    key = row["handoff_id"]
    command = [*host.argv, "--consume", key]
    loop = asyncio.get_running_loop()
    posts = []
    async with _client() as server:
        admin = {"X-Admin-API-Key": "fixture-reader-key"}
        windows = []
        committed = []

        def begin(req, send):
            posts.append(req.headers["Idempotency-Key"])
            if outcome == "refused" and len(posts) == 1:
                result = asyncio.run_coroutine_threadsafe(
                    server.post("/api/maintenance-windows", headers=admin, json=_window_body()), loop).result(10)
                assert result.status_code == 201
                windows.append(result.json()["id"])
            response = send(req)
            if len(posts) == 1 and outcome == "lost-then-terminal":
                assert response.status_code == 200
                committed.append(response.json())
                raise httpx.ReadTimeout("response lost")
            if len(posts) == 1 and outcome == "refused":
                assert response.status_code == 409 and response.json()["detail"]["code"] == "maintenance_window_admission_closed"
                host.slots[0]["state"] = "busy"
                host.inventory.write_text(json.dumps({"slots": host.slots}))
            return response
        intercept_begin(host, monkeypatch, begin)
        if outcome == "refused":
            await invoke(command, capsys, hold="maintenance_window_admission_closed")
            closed = await server.post(f"/api/maintenance-windows/{windows[0]}/cancel", headers=admin, json={})
            assert closed.status_code == 200
            runs = await server.get("/api/agent/me/runs", headers={"X-Agent-API-Key": host.keys["Consumer"]})
            assert not [r for r in runs.json() if r["assignment_id"] == row["assignment_id"]]
        else:
            if outcome == "lost-then-terminal":
                await invoke(command, capsys, hold="begin_outcome_unknown")
                receipt, = committed
            else:
                receipt = (await invoke(command, capsys))["begin_receipt"]
            host.slots[0]["state"] = "busy"
            host.inventory.write_text(json.dumps({"slots": host.slots}))
            body = {k: receipt[k] for k in ("claim_id", "claim_generation")}
            body.update(assignment_id=row["assignment_id"], run_id=receipt["run"]["id"],
                        expected_task_version=receipt["task"]["version"], status="canceled", evidence={"host": "stopped"})
            ended = await server.post("/api/agent/me/work/fail", json=body,
                                      headers={"X-Agent-API-Key": host.keys["Consumer"], "Idempotency-Key": "end-run"})
            assert ended.status_code == 200, ended.text
        await invoke(host.argv, capsys)
        await excluded(host, capsys, "runtime_busy")
        host.slots[0]["state"] = "free"
        host.inventory.write_text(json.dumps({"slots": host.slots}))
        await excluded(host, capsys)
        # Reconcile the original scope even after its worker is removed.
        host.instance.write_text(host.instance.read_text().split("[[dispatch.workers]]")[0]
                                 .replace("[dispatch]", "[dispatch]\nworkers=[]"))
        released = await invoke(host.argv, capsys)
        assert released["reservation_count"] == 0
        scope = next(j for j in json.loads(host.journal.read_bytes())["scopes"].values() if key in j["begin_attempts"])
        assert scope["begin_attempts"][key]["released"] == {
            "terminal": "run_canceled", "refused": "maintenance_window_admission_closed",
            "lost-then-terminal": "assignment_cancelled"}[outcome]
        successor, = (await invoke(host.other, capsys))["lanes"]
        assert (successor["assignment_id"], successor["queue_rank"]) == (lanes[2][3], 3)
        await invoke(command, capsys, hold="unknown_or_withdrawn_handoff")
        assert (await invoke(host.other, capsys))["lanes"] == [successor]
        await invoke([*host.other, "--consume", successor["handoff_id"]], capsys)
        assert posts == [key, successor["handoff_id"]]
        record_property("ownership", json.dumps({"slot": row["slot"], "prior_handoff": key,
            "release": scope["begin_attempts"][key]["released"], "successor_handoff": successor["handoff_id"],
            "successor_assignment": successor["assignment_id"], "rank": successor["queue_rank"], "posted_keys": posts}))


@pytest.mark.parametrize("fault", ["gateway", "malformed-conflict", "mismatched-receipt", "queue-read", "renewed",
                                   "expired", "probe", "journal-read", "journal-write"])
async def test_shared_slot_retains_owner_when_begin_evidence_is_inconclusive(shared_projects, dispatch_fixture,
                                                                             capsys, monkeypatch, fault, record_property):
    from app.cli import iteration_dispatch as dispatch

    host = shared_projects
    _, factory, *_ = dispatch_fixture
    row, = (await host.dispatch("start_assigned"))["lanes"]
    key = row["handoff_id"]
    command = [*host.argv, "--consume", key]
    receipts = []
    def begin(req, send):
        response = send(req)
        if response.status_code == 200:
            receipts.append(response.json())
        if len(receipts) == 1 and response.status_code == 200:
            if fault == "gateway":
                return httpx.Response(502, text="gateway failed")
            if fault == "malformed-conflict":
                return httpx.Response(409, text="unrecognized conflict")
            if fault == "mismatched-receipt":
                body = response.json()
                body["run"]["assignment_id"] += 1
                return httpx.Response(200, json=body)
        return response

    intercept_begin(host, monkeypatch, begin)
    lost = {"gateway": "workchord_begin_refused_502", "mismatched-receipt": "begin_receipt_mismatch",
            "malformed-conflict": "workchord_begin_refused_409"}
    await invoke(command, capsys, hold=lost.get(fault))
    receipt, = receipts
    await excluded(host, capsys)
    headers = {"X-Agent-API-Key": host.keys["Consumer"]}
    with monkeypatch.context() as patch:
        if fault == "queue-read":
            send = host.request
            def unavailable(req):
                if req.url.path == "/api/agent/me/work" and req.headers["X-Agent-API-Key"] == host.keys["Consumer"]:
                    return httpx.Response(503)
                return send(req)
            patch.setattr(host, "request", unavailable)
            await invoke(host.argv, capsys)
            await invoke(command, capsys, hold="WorkChord read failed")
        elif fault == "probe":
            host.inventory.write_text("invalid inventory")
            await invoke(command, capsys, hold="runtime_unavailable")
            await excluded(host, capsys, "runtime_unavailable")
            host.inventory.write_text(json.dumps({"slots": host.slots}))
        elif fault == "renewed":
            async with _client() as server:
                renewed = await server.post("/api/agent/me/work/renew", headers={**headers, "Idempotency-Key": "renew"},
                    json={"assignment_id": row["assignment_id"], "run_id": receipt["run"]["id"],
                          "claim_id": receipt["claim_id"], "claim_generation": receipt["claim_generation"],
                          "expected_task_version": receipt["task"]["version"], "lease_seconds": 1800})
            assert renewed.status_code == 200, renewed.text
            await invoke(command, capsys, hold="agent_state_conflict")
        elif fault == "expired":
            async with factory() as db:
                task = await db.get(Task, row["task_id"])
                task.claim_expires_at -= timedelta(days=2)
                await db.commit()
            held = await invoke(host.argv, capsys)
            assert held["lanes"][0]["queue_state"] == "attention_required"
            await invoke(command, capsys, hold=held["lanes"][0]["reason"])
        elif fault.startswith("journal-"):
            before = host.journal.read_bytes()
            if fault == "journal-read":
                def unreadable(path):
                    raise cli.Hold("Cannot read JSON input")
                patch.setattr(dispatch, "load_json", unreadable)
            else:
                def full_disk(path, ledger):
                    raise OSError("fixture disk full")
                patch.setattr(dispatch, "write_json_atomic", full_disk)
            for argv in (command, host.other):
                await invoke(argv, capsys, hold="Cannot")
            assert host.journal.read_bytes() == before
    await excluded(host, capsys)
    async with _client() as server:
        runs = (await server.get("/api/agent/me/runs", headers=headers)).json()
    assert [r["id"] for r in runs if r["assignment_id"] == row["assignment_id"] and r["status"] == "running"] == [
        receipt["run"]["id"]]
    state = next(j for j in json.loads(host.journal.read_bytes())["scopes"].values() if key in j["begin_attempts"])
    assert not state["begin_attempts"][key].get("released") and state["reservation_count"] == 0
    record_property("ownership", json.dumps({"fault": fault, "slot": row["slot"], "assignment": row["assignment_id"],
        "active_run": receipt["run"]["id"], "contender_reservations": 0, "owner_released": False}))
    assert receipt["claim_id"] not in host.journal.read_text()
    if fault in lost or fault in {"queue-read", "probe", "journal-read", "journal-write"}:
        assert (await invoke(command, capsys))["begin_receipt"] == receipt


async def test_refused_handoff_stays_retired_when_same_assignment_is_reoffered(shared_projects, monkeypatch, capsys):
    from tests.test_maintenance_window import _window_body

    host = shared_projects
    row, = (await host.dispatch("start_assigned"))["lanes"]
    loop = asyncio.get_running_loop()
    admin = {"X-Admin-API-Key": "fixture-reader-key"}
    async with _client() as server:
        def refuse(req, send):
            window = asyncio.run_coroutine_threadsafe(
                server.post("/api/maintenance-windows", headers=admin, json=_window_body()), loop).result(10)
            assert window.status_code == 201
            response = send(req)
            assert response.status_code == 409
            close = server.post(f"/api/maintenance-windows/{window.json()['id']}/cancel", headers=admin, json={})
            assert asyncio.run_coroutine_threadsafe(close, loop).result(10).status_code == 200
            return response
        with monkeypatch.context() as patch:
            intercept_begin(host, patch, refuse)
            await invoke([*host.argv, "--consume", row["handoff_id"]], capsys, hold="maintenance_window_admission_closed")
    fresh, = (await host.dispatch("start_assigned"))["lanes"]
    assert fresh["begin"] == row["begin"] and fresh["queue_rank"] == row["queue_rank"]
    assert fresh["handoff_id"] != row["handoff_id"]
    await invoke([*host.argv, "--consume", row["handoff_id"]], capsys, hold="unknown_or_withdrawn_handoff")
    await excluded(host, capsys)
    receipt = (await invoke([*host.argv, "--consume", fresh["handoff_id"]], capsys))["begin_receipt"]
    assert receipt["assignment"]["id"] == row["assignment_id"]


async def test_refused_retry_keeps_slot_for_delayed_original_request(shared_projects, monkeypatch, capsys):
    from tests.test_maintenance_window import _window_body

    host = shared_projects
    row, = (await host.dispatch("start_assigned"))["lanes"]
    command = [*host.argv, "--consume", row["handoff_id"]]
    pending = []
    def delay(req, send):
        pending.append(req)
        raise httpx.ReadTimeout("request still in transit")

    with monkeypatch.context() as patch:
        intercept_begin(host, patch, delay)
        await invoke(command, capsys, hold="begin_outcome_unknown")
    loop = asyncio.get_running_loop()
    admin = {"X-Admin-API-Key": "fixture-reader-key"}
    async with _client() as server:
        windows = []
        def refuse_retry(req, send):
            window = asyncio.run_coroutine_threadsafe(
                server.post("/api/maintenance-windows", headers=admin, json=_window_body()), loop).result(10)
            assert window.status_code == 201
            windows.append(window.json()["id"])
            return send(req)
        with monkeypatch.context() as patch:
            intercept_begin(host, patch, refuse_retry)
            await invoke(command, capsys, hold="maintenance_window_admission_closed")
        closed = await server.post(f"/api/maintenance-windows/{windows[0]}/cancel", headers=admin, json={})
        assert closed.status_code == 200
    await excluded(host, capsys)
    request, = pending
    delivered = await asyncio.to_thread(host.request, request)
    assert delivered.status_code == 200
    await excluded(host, capsys)
    assert (await invoke(command, capsys))["begin_receipt"] == delivered.json()


async def test_other_scope_observing_same_run_preserves_original_replay(shared_projects, capsys, monkeypatch):
    host = shared_projects
    row, = (await host.dispatch("start_assigned"))["lanes"]
    command = [*host.argv, "--consume", row["handoff_id"]]
    receipt = (await invoke(command, capsys))["begin_receipt"]
    # A second checkout of the same project sees the same authenticated worker.
    profile = host.tmp / "other-repo/.workchord/repository.toml"
    profile.write_text(profile.read_text().replace('base_branch="trunk"', 'base_branch="reviewed"'))
    observer = list(host.other)
    observer[observer.index("--instance-profile") + 1] = str(host.instance)
    observation, = (await invoke(observer, capsys))["lanes"]
    assert observation["reason"] == "resume" and observation["assignment_id"] == row["assignment_id"]
    assert (await invoke(command, capsys))["begin_receipt"] == receipt

    async with _client() as server:
        ended = await server.post("/api/agent/me/work/fail", headers={"X-Agent-API-Key": host.keys["Consumer"],
            "Idempotency-Key": "stop-observed"}, json={"assignment_id": row["assignment_id"], "run_id": receipt["run"]["id"],
            "claim_id": receipt["claim_id"], "claim_generation": receipt["claim_generation"],
            "expected_task_version": receipt["task"]["version"], "status": "canceled", "evidence": {"host": "stopped"}})
        assert ended.status_code == 200
    send = host.request
    def busy_during_terminal_read(req):
        response = send(req)
        if req.url.path == f"/api/agent/runs/{receipt['run']['id']}":
            assert response.json()["status"] == "canceled"
            host.slots[0]["state"] = "busy"
            host.inventory.write_text(json.dumps({"slots": host.slots}))
        return response
    with monkeypatch.context() as patch:
        patch.setattr(host, "request", busy_during_terminal_read)
        await invoke(host.argv, capsys)
    journals = json.loads(host.journal.read_bytes())["scopes"].values()
    attempt, = [j["begin_attempts"][row["handoff_id"]] for j in journals if row["handoff_id"] in j["begin_attempts"]]
    assert not attempt.get("released")
    host.slots[0]["state"] = "free"
    host.inventory.write_text(json.dumps({"slots": host.slots}))
    await invoke(host.argv, capsys)
    # The observer's older resume row cannot acquire a second claim on this run.
    successor, = (await invoke(host.other, capsys))["lanes"]
    assert (successor["status"], successor["queue_rank"]) == ("reserved", 3)


async def test_independent_origins_exclude_only_the_physical_slot(dispatch_fixture, capsys):
    host, *_ = dispatch_fixture
    host.share_slot("Consumer")
    foreign, = (await host.dispatch("start_assigned"))["lanes"]
    path = host.tmp / "state/dispatch.json"
    ledger = json.loads(path.read_bytes())
    scope, = ledger["scopes"].values()
    scope["scope"]["instance"] = "https://independent.example"
    from app.cli.iteration_ci import digest
    path.write_text(json.dumps({"scopes": {digest(scope["scope"]): scope}}))
    blocked, = (await invoke(host.argv, capsys))["lanes"]
    assert blocked["reason"] == "capacity_reserved"
    host.slots.append({**host.slots[0], "id": "second-slot"})
    host.instance.write_text(host.instance.read_text().replace('slot="Consumer"', 'slot="second-slot"'))
    (host.tmp / "slots.json").write_text(json.dumps({"slots": host.slots}))
    local, = (await invoke(host.argv, capsys))["lanes"]
    assert (local["status"], local["slot"]) == ("reserved", "second-slot")
    assert (local["task_id"], local["profile_id"]) == (foreign["task_id"], foreign["profile_id"])
    receipt = (await invoke([*host.argv, "--consume", local["handoff_id"]], capsys))["begin_receipt"]
    assert receipt["assignment"]["id"] == local["assignment_id"]


async def test_pending_legacy_origin_recovers_original_handoff(shared_projects, capsys):
    from app.cli.iteration_ci import digest
    from app.cli.iteration_dispatch import HANDOFF_FIELDS

    host = shared_projects
    row, = (await host.dispatch("start_assigned"))["lanes"]
    previous, = json.loads(host.journal.read_bytes())["scopes"].values()
    previous["scope"]["instance"] += "/"
    original = digest({"scope": previous["scope"], **{key: row[key] for key in HANDOFF_FIELDS}})
    assert original != row["handoff_id"]
    row["handoff_id"] = original
    previous.update(lanes=[], reservation_count=0, begin_attempts={original: row})
    host.journal.write_text(json.dumps({"scopes": {digest(previous["scope"]): previous}}))
    await excluded(host, capsys)
    await host.dispatch("begin_outcome_unknown")
    receipt = (await invoke([*host.argv, "--consume", original], capsys))["begin_receipt"]
    assert receipt["assignment"]["id"] == row["assignment_id"]
    current = next(j for j in json.loads(host.journal.read_bytes())["scopes"].values() if j["begin_attempts"])
    assert list(current["begin_attempts"]) == [original]
    assert current["begin_attempts"][original]["run_id"] == receipt["run"]["id"]
    await excluded(host, capsys)
