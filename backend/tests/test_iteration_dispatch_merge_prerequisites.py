"""Portable dispatch under an iteration that requires verified prerequisite merges."""

import asyncio
import json
from pathlib import Path

import httpx
import pytest
from sqlalchemy import select

from app.cli import iteration_publish as cli
from app.models.agent import AgentActor, AgentIdempotencyRecord, AgentRun, AgentTaskAssignment
from app.models.external_link import ExternalLink
from app.models.identity import Principal
from app.models.iteration import Iteration
from app.models.task import Task, TaskDependency
from app.models.task_brief import TaskReviewRecord
from app.services.external_link_service import ExternalLinkService
from app.utils import time
from tests.test_agent_discovery_report import frozen_working_day  # noqa: F401
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_iteration_dispatch import REPO, URL, approve_stack, dispatch_fixture, git, invoke  # noqa: F401
from tests.test_schedule_follows_actual_dates import _client


def commit(root, message, *parents):
    tree = git(root, "rev-parse", f"{parents[0]}^{{tree}}")
    return git(root, "commit-tree", tree, *[arg for parent in parents for arg in ("-p", parent)], "-m", message)


async def observe_merge(db, task_id, number, head, merge, branch="trunk"):
    """Record the provider-written merge observation a refresh or webhook would store."""
    url = f"{URL}/pull/{number}"
    link = await db.scalar(select(ExternalLink).where(
        ExternalLink.entity_type == "task", ExternalLink.entity_id == task_id, ExternalLink.url == url))
    if link is None:
        link = await ExternalLinkService(db).create_task_github_link(task_id, url, commit=False)
    link.status = "merged"
    link.metadata_json = {**link.metadata_json, "base_ref": branch, "head_sha": head, "merge_commit_sha": merge}
    link.github_merge_observation = {"external_key": f"{REPO}#{number}", "base_ref": branch, "merge_commit_sha": merge}
    await db.commit()
    return link.id


async def accept_independently(db, task_id):
    task = await db.get(Task, task_id)
    reviewer = Principal(kind="human", display_name="Independent reviewer")
    db.add(reviewer)
    await db.flush()
    task.status, task.accepted_at, task.accepted_version = "closed", time.utc_now(), task.version
    task.accepted_by_principal_id = reviewer.id
    db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version,
                            brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
                            principal_id=reviewer.id, verdict="accept", kind="review", reason="Accepted",
                            evidence="{}", created_at=time.utc_now()))
    await db.commit()


async def merged_predecessor(db, scenario, dependent_id, head, merge):
    """An accepted predecessor whose authenticated submission merged into the target."""
    task = Task(title="Merged predecessor", project_id=scenario.projects[0], iteration_id=scenario.iterations[0],
                status="resolved", effort_hours=1, resolved_at=time.utc_now())
    worker = AgentActor(name="merged-predecessor-worker", display_name="Worker", api_key_hash="merged-predecessor")
    db.add_all([task, worker])
    await db.flush()
    # Link the pull request first: linking revises the task the submission then names.
    await ExternalLinkService(db).create_task_github_link(task.id, f"{URL}/pull/7", commit=False)
    await db.commit()
    await db.refresh(task)
    assignment =AgentTaskAssignment(task_id=task.id, actor_id=worker.id, purpose="execution", state="fulfilled",
                                     task_version=task.version)
    db.add(assignment)
    await db.flush()
    run = AgentRun(task_id=task.id, actor_id=worker.id, assignment_id=assignment.id, claim_generation=1,
                   status="succeeded", ended_at=time.utc_now(), commit_url=f"{URL}/commit/{head}",
                   pr_url=f"{URL}/pull/7")
    db.add(run)
    await db.flush()
    response = {"task": {"id": task.id, "status": "resolved", "version": task.version,
                         "brief_revision": task.brief_revision, "artifact_revision": task.artifact_revision,
                         "resolved_at": task.resolved_at.isoformat()},
                "assignment": {"id": assignment.id, "task_version": task.version},
                "run": {"id": run.id, "actor_id": worker.id, "status": "succeeded", "commit_url": run.commit_url,
                        "pr_url": run.pr_url, "artifact_links": []}}
    db.add(AgentIdempotencyRecord(actor_id=worker.id, operation="work.submit", target_type="assignment",
                                  target_id=assignment.id, idempotency_key="merged-predecessor",
                                  request_hash="a" * 64, response_payload=json.dumps({"response": response})))
    db.add(TaskDependency(task_id=dependent_id, depends_on_id=task.id))
    await db.commit()
    await accept_independently(db, task.id)
    await observe_merge(db, task.id, 7, head, merge)
    return task.id


async def strict_policy(factory, scenario, *, enabled=True, branch="trunk"):
    async with factory() as db:
        iteration = await db.get(Iteration, scenario.iterations[0])
        iteration.require_merged_prerequisites = enabled
        iteration.prerequisite_repository, iteration.prerequisite_branch = REPO, branch
        await db.commit()


async def consumer_runs(factory, task_id):
    async with factory() as db:
        return (await db.scalars(select(AgentRun).where(AgentRun.task_id == task_id))).all()


def lane(journal, actor_id):
    return next(row for row in journal["lanes"] if row["actor_id"] == actor_id)


@pytest.fixture
async def incident(dispatch_fixture):
    """A free worker, a pre-merge stack approval, an open predecessor PR and another merged predecessor."""
    host, factory, scenario, lanes, provider, pred, version, _ = dispatch_fixture
    consumer = lanes[0]
    root = host.tmp / "repo"
    other = commit(root, "Other change", provider.base)
    provider.base = commit(root, "Merge other change", provider.base, other)
    async with factory() as db:
        merged = await merged_predecessor(db, scenario, consumer[2], other, provider.base)
    approve_stack(host, consumer[2], pred, version, provider, scenario)
    await strict_policy(factory, scenario)
    replay = Incident(host, factory, scenario, lanes, provider, pred, merged, root)
    replay.other_head, replay.other_merge = other, provider.base
    return replay


class Incident:
    def __init__(self, host, factory, scenario, lanes, provider, pred, merged, root):
        self.host, self.factory, self.scenario, self.lanes = host, factory, scenario, lanes
        self.provider, self.pred, self.merged, self.root = provider, pred, merged, root

    async def merge_predecessor(self, *, branch="trunk"):
        """Merge the reviewed head into the target, then accept it independently."""
        self.merge = commit(self.root, "Merge reviewed change", self.provider.base, self.provider.head)
        self.provider.base = self.merge
        async with self.factory() as db:
            await accept_independently(db, self.pred)
            self.link = await observe_merge(db, self.pred, self.provider.pr["number"], self.provider.head,
                                            self.merge, branch)


async def ready(incident):
    await incident.merge_predecessor()
    expected = ("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    return await incident.host.dispatch(*expected), expected


async def test_incident_replay_holds_until_verified_merges_then_starts_once(incident, capsys):
    host, factory, lanes, provider = incident.host, incident.factory, incident.lanes, incident.provider
    consumer, delivery, independent = lanes
    held = await host.dispatch("delivery_prerequisite_unavailable", "delivery_prerequisite_unavailable", "start_assigned")
    row = lane(held, consumer[1])
    assert row["status"] == "held" and not {"handoff_id", "begin", "checkout", "source"}.intersection(row)
    assert row["stack_approval"] == "preparation_only"
    hold, = row["delivery_holds"]
    assert hold["target_id"] == incident.pred and hold["hold"]["next_owner"] == row["next_owner"] == "reviewer"
    assert held["reservation_count"] == 1 and lane(held, independent[1])["status"] == "reserved"
    assert await consumer_runs(factory, consumer[2]) == []

    # An older server, or one without the policy, cannot decide merges: the profile still holds.
    host.instance.write_text(host.instance.read_text().replace(
        "allow_early_start=true", "allow_early_start=true\nrequire_merged_prerequisites=true"))
    await strict_policy(factory, incident.scenario, enabled=False)
    unavailable = await host.dispatch("merge_prerequisite_decision_unavailable", "delivery_prerequisite_unavailable",
                                      "start_assigned")
    assert lane(unavailable, consumer[1])["next_owner"] == "pm"
    assert "handoff_id" not in lane(unavailable, consumer[1])

    # Both merges are verified on the iteration's branch, which is not this checkout's target.
    await strict_policy(factory, incident.scenario, branch="release")
    await incident.merge_predecessor(branch="release")
    async with factory() as db:
        await observe_merge(db, incident.merged, 7, incident.other_head, incident.other_merge, "release")
    wrong = await host.dispatch("prerequisite_merge_wrong_branch", "delivery_prerequisite_unavailable", "start_assigned")
    assert lane(wrong, consumer[1])["next_owner"] == "pm" and "handoff_id" not in lane(wrong, consumer[1])

    # The intended branch, but the selected target does not contain the recorded merge.
    await strict_policy(factory, incident.scenario)
    stray = commit(incident.root, "Unreachable merge", incident.merge)
    async with factory() as db:
        await observe_merge(db, incident.merged, 7, incident.other_head, incident.other_merge)
        await observe_merge(db, incident.pred, provider.pr["number"], provider.head, stray)
    absent = await host.dispatch("prerequisite_merge_not_in_target", "delivery_prerequisite_unavailable", "start_assigned")
    assert lane(absent, consumer[1])["next_owner"] == "pm" and "handoff_id" not in lane(absent, consumer[1])

    async with factory() as db:
        await observe_merge(db, incident.pred, provider.pr["number"], provider.head, incident.merge)
    started = await host.dispatch("start_assigned", "delivery_prerequisite_unavailable", "start_assigned")
    row = lane(started, consumer[1])
    assert row["source"]["branch"] == "trunk" and row["source"]["head"] == provider.base == incident.merge
    assert [(m["task_id"], m["merge_commit"]) for m in row["source"]["prerequisite_merges"]] == sorted(
        [(incident.pred, incident.merge), (incident.merged, incident.other_merge)])
    assert "checkout" not in row and row["stack_approval"] == "preparation_only"
    receipt = (await invoke([*host.argv, "--consume", row["handoff_id"]], capsys))["begin_receipt"]
    assert receipt["task"]["id"] == consumer[2]
    assert [run.id for run in await consumer_runs(factory, consumer[2])] == [receipt["run"]["id"]]


@pytest.mark.parametrize("change", ["rework", "changed_head", "missing_merge"])
async def test_changed_prerequisite_withdraws_reservation(incident, capsys, change):
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_domain_service import TaskDomainService

    host, factory, lanes = incident.host, incident.factory, incident.lanes
    consumer, _, independent = lanes
    reserved, expected = await ready(incident)
    handoff = lane(reserved, consumer[1])["handoff_id"]
    other = lane(reserved, independent[1])
    async with factory() as db:
        if change == "rework":
            pred = await db.get(Task, incident.pred)
            await TaskDomainService(db).command(pred.id, TaskActionRequest(
                action="reopen", expected_version=pred.version, reason="The accepted deliverable needs rework"))
        else:
            link = await db.get(ExternalLink, incident.link)
            if change == "changed_head":
                link.metadata_json = {**link.metadata_json, "head_sha": "e" * 40}
            else:
                link.github_merge_observation = None
        await db.commit()
    # Consumption reconciles first and refuses the issued handoff.
    await invoke([*host.argv, "--consume", handoff], capsys, hold="delivery_prerequisite_unavailable")
    withdrawn = await host.dispatch("delivery_prerequisite_unavailable", *expected[1:])
    row = lane(withdrawn, consumer[1])
    assert not {"handoff_id", "begin"}.intersection(row) and row["delivery_holds"][0]["target_id"] == incident.pred
    assert row["next_owner"] == row["delivery_holds"][0]["hold"]["next_owner"]
    assert withdrawn["reservation_count"] == 1 and lane(withdrawn, independent[1]) == other
    await invoke([*host.argv, "--consume", handoff], capsys, hold="unknown_or_withdrawn_handoff")
    assert await consumer_runs(factory, consumer[2]) == []
    journal, = json.loads((host.tmp / "state/dispatch.json").read_text())["scopes"].values()
    assert handoff not in journal["begin_attempts"]
    # Release is idempotent, and the reviewed branch and its evidence are untouched.
    again = await host.dispatch("delivery_prerequisite_unavailable", *expected[1:])
    assert again["lanes"] == withdrawn["lanes"]
    assert git(incident.root, "rev-parse", "reviewed") == incident.provider.head


async def change_prerequisite(incident, change):
    """Apply one change to the merged predecessor and return the hold dispatch should report."""
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_domain_service import TaskDomainService

    async with incident.factory() as db:
        if change == "rework":
            pred = await db.get(Task, incident.pred)
            await TaskDomainService(db).command(pred.id, TaskActionRequest(
                action="reopen", expected_version=pred.version, reason="The accepted deliverable needs rework"))
            await db.commit()
            return "prerequisite_acceptance_required"
        link = await db.get(ExternalLink, incident.link)
        if change == "changed_head":
            link.metadata_json = {**link.metadata_json, "head_sha": "e" * 40}
        else:
            link.github_merge_observation = None
        await db.commit()
    return "provider_merge_not_confirmed"


@pytest.mark.parametrize("change", ["missing_merge", "rework", "changed_head"])
async def test_changed_prerequisite_after_lost_begin_response_routes_run_to_worker(incident, monkeypatch, capsys,
                                                                                   change):
    host, factory, lanes = incident.host, incident.factory, incident.lanes
    consumer, _, independent = lanes
    reserved, _ = await ready(incident)
    handoff = lane(reserved, consumer[1])["handoff_id"]
    original = cli.WorkChordClient.__init__
    posts = []

    def with_lost_response(worker, *args, **kwargs):
        original(worker, *args, **kwargs)
        post = worker.client.post

        def delivered(*args, **kwargs):
            response = post(*args, **kwargs)
            posts.append(response.status_code)
            raise httpx.ReadTimeout("fixture lost begin response")
        worker.client.post = delivered

    monkeypatch.setattr(cli.WorkChordClient, "__init__", with_lost_response)
    await invoke([*host.argv, "--consume", handoff], capsys, hold="begin_outcome_unknown")
    run, = await consumer_runs(factory, consumer[2])
    reason = await change_prerequisite(incident, change)
    await invoke([*host.argv, "--consume", handoff], capsys, hold=reason)
    assert posts == [200]
    journal, = json.loads((host.tmp / "state/dispatch.json").read_text())["scopes"].values()
    row = lane(journal, consumer[1])
    assert row["queue_state"] == "resume" and row["reason"] == reason
    assert row["next_owner"] == "worker" and row["delivery_holds"][0]["target_id"] == incident.pred
    assert not journal["begin_attempts"][handoff].get("released")
    assert lane(journal, independent[1])["status"] == "reserved"
    # The live run keeps its slot: the next reconciliation does not offer it again.
    after = await host.dispatch(reason, "delivery_prerequisite_unavailable", "start_assigned")
    assert lane(after, consumer[1])["next_owner"] == "worker"
    assert [(r.id, r.status) for r in await consumer_runs(factory, consumer[2])] == [(run.id, "running")]


@pytest.mark.parametrize("change", ["different_merge", "rewritten_base"])
async def test_resumed_run_rechecks_recorded_merges_and_live_target(incident, capsys, change):
    host, factory, lanes, provider = incident.host, incident.factory, incident.lanes, incident.provider
    consumer = lanes[0]
    reserved, _ = await ready(incident)
    row = lane(reserved, consumer[1])
    await invoke([*host.argv, "--consume", row["handoff_id"]], capsys)
    if change == "different_merge":
        # Still a verified merge on the target, but not the one this run started from.
        provider.base = commit(incident.root, "Merge reviewed change again", provider.base, provider.head)
        async with factory() as db:
            await observe_merge(db, incident.pred, provider.pr["number"], provider.head, provider.base)
        reason = "prerequisite_evidence_changed"
    else:
        # The target is rewritten to a history without the recorded merges.
        provider.base = commit(incident.root, "Rewritten target", incident.other_head)
        reason = "prerequisite_merge_not_in_target"
    held = await host.dispatch(reason, "delivery_prerequisite_unavailable", "start_assigned")
    resumed = lane(held, consumer[1])
    assert resumed["queue_state"] == "resume" and resumed["next_owner"] == "worker"
    assert resumed["source"] == row["source"]
    run, = await consumer_runs(factory, consumer[2])
    assert run.status == "running"


@pytest.mark.parametrize("value", ['"true"', "1"])
async def test_non_boolean_profile_requirement_fails_loudly(incident, capsys, value):
    host = incident.host
    host.instance.write_text(host.instance.read_text().replace(
        "allow_early_start=true", f"allow_early_start=true\nrequire_merged_prerequisites={value}"))
    (host.tmp / "slots.json").write_text(json.dumps({"slots": host.slots}))
    await invoke(host.argv, capsys, hold="require_merged_prerequisites to a TOML boolean")


async def test_prerequisite_change_during_begin_withholds_launch(incident, monkeypatch, capsys):
    host, factory, lanes = incident.host, incident.factory, incident.lanes
    consumer = lanes[0]
    reserved, _ = await ready(incident)
    handoff = lane(reserved, consumer[1])["handoff_id"]
    loop = asyncio.get_running_loop()
    original = cli.WorkChordClient.__init__

    async def drop_merge():
        async with factory() as db:
            (await db.get(ExternalLink, incident.link)).github_merge_observation = None
            await db.commit()

    def with_change(worker, *args, **kwargs):
        original(worker, *args, **kwargs)
        post = worker.client.post

        def delivered(*args, **kwargs):
            response = post(*args, **kwargs)
            asyncio.run_coroutine_threadsafe(drop_merge(), loop).result(10)
            return response
        worker.client.post = delivered

    monkeypatch.setattr(cli.WorkChordClient, "__init__", with_change)
    await invoke([*host.argv, "--consume", handoff], capsys, hold="Reconcile before launch: provider_merge_not_confirmed")
    journal, = json.loads((host.tmp / "state/dispatch.json").read_text())["scopes"].values()
    row = lane(journal, consumer[1])
    run, = await consumer_runs(factory, consumer[2])
    assert row["run_id"] == run.id and row["next_owner"] == "worker" and run.status == "running"
    assert row["delivery_holds"][0]["target_id"] == incident.pred
    async with _client() as server:
        detail = (await server.get(f"/api/tasks/{incident.pred}", headers={"X-Admin-API-Key": "fixture-reader-key"})).json()
    assert incident.provider.pr["url"] in {link["url"] for link in detail["external_links"]}
    assert Path(host.tmp / "repo").exists()
