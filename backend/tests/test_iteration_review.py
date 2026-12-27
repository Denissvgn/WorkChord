"""Exercise reviewer reconciliation through the CLI and a disposable WorkChord app."""

from argparse import Namespace
import asyncio
from contextlib import ExitStack
from datetime import timedelta
from functools import partial
import hmac
from importlib.metadata import entry_points
import json
import multiprocessing
import subprocess
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import select

from app.cli import iteration_publish, iteration_review
from app.cli.iteration_ci import naming_files_beside
from app.config import get_settings
from app.main import app
from app.models.agent import AgentModelCatalogEntry
from app.models.identity import Principal, WorkspaceAuthorityState
from app.models.project import Project
from app.models.team_member import TeamMember
from app.schemas.task import TaskCreate
from app.schemas.task_brief import BriefCriterion, TaskBrief
from app.services.github_status_service import GitHubStatusService
from app.services.task_service import TaskService
from tests.support.host_names import CHECKOUT, REVIEWS, names_host
from tests.support.unusable_input import STATES, saved, unusable
from tests.test_agent_discovery_report import frozen_working_day
from tests.test_agent_team_setup_qualification import provision_ready_topology
from tests.test_delivery_scenarios import delivery_store


REPO = "acme/delivery"
PR = f"https://github.com/{REPO}/pull/7"
HEAD = "a" * 40
MERGE = "c" * 40
EARLIER_PR = f"https://github.com/{REPO}/pull/6"
EARLIER_HEAD = "f" * 40


def command_headers(key, operation):
    return {"X-Agent-API-Key": key, "Idempotency-Key": operation,
            "X-Agent-Rationale": "Independent review of submitted delivery", "X-Correlation-ID": operation}


def timed_out(root):
    raise subprocess.TimeoutExpired(["gh", "pr", str(root)], 60)


def signed_merge(observed):
    webhook_body = json.dumps({"action": "closed", "repository": {"full_name": REPO},
                               "pull_request": observed}).encode()
    webhook_headers = {"X-GitHub-Event": "pull_request", "X-GitHub-Delivery": "disposable-merge",
                       "X-Hub-Signature-256": "sha256=" + hmac.digest(
                           b"disposable-webhook-secret", webhook_body, "sha256").hex()}
    return webhook_body, webhook_headers


def restarted_reviewer(channel, args, provider):
    """Run the real command in a fresh interpreter with only fixture transports."""
    with channel, pytest.MonkeyPatch.context() as patch:
        def send(request):
            channel.send((request.method, str(request.url), dict(request.headers), request.read()))
            status, content = channel.recv()
            return httpx.Response(status, content=content)

        patch.setattr(httpx, "Client", partial(httpx.Client, transport=httpx.MockTransport(send)))
        patch.setattr(iteration_review.GitHubCli, "read_pull_request", lambda self, repo, number: provider)
        launcher, = entry_points(group="console_scripts", name="workchord-iteration")
        channel.send(launcher.load()(args))


@pytest.fixture
async def submitted_delivery(tmp_path, delivery_store, frozen_working_day, monkeypatch, request, deployed_agent_skill_release):
    mode = getattr(request, "param", "supervised")
    strict = mode in {"publisher-policy", "resubmission"}
    if mode == "resubmission":
        monkeypatch.setenv("MODEL_AWARE_ROUTING_MODE", "shadow")
    factory, scenario, _ = delivery_store
    coordinator_key = "disposable-canonical-readback"
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", coordinator_key)
    monkeypatch.setenv("GITHUB_TOKEN", "disposable-provider-key")
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", "disposable-webhook-secret")
    get_settings.cache_clear()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as api:
        async with factory() as db:
            operator = Principal(kind="system", display_name="Canonical readback")
            db.add(operator)
            await db.flush()
            db.add(WorkspaceAuthorityState(id=1, operator_principal_id=operator.id))
            team = await provision_ready_topology(db, two_workers=False)
            worker_spec, reviewer_spec = team.manifest.workers[0], team.manifest.verifiers[0]
            if strict:
                project = await db.get(Project, scenario.projects[0])
                project.require_different_review_publisher = True
                for member, publisher in ((worker_spec, "worker-publisher"), (reviewer_spec, "reviewer-publisher")):
                    model = await db.scalar(select(AgentModelCatalogEntry).where(
                        AgentModelCatalogEntry.key == member.default_model_binding_key))
                    model.publisher_key = publisher
            worker_actor, verifier = (team.actors[member.actor_key] for member in (worker_spec, reviewer_spec))
            pm_key, worker_key, reviewer_key = (team.sink.keys[member.actor_key]
                                                for member in (team.manifest.controller, worker_spec, reviewer_spec))
            pm, worker, reviewer = ({"X-Agent-API-Key": key} for key in (pm_key, worker_key, reviewer_key))
            capacity = None
            if mode == "resubmission":
                capacity = TeamMember(name="Delivery worker", position="Engineer", iteration_id=scenario.iterations[0],
                                      profile_id=worker_actor.profile_id)
                db.add(capacity)
                await db.flush()
            task_row = await TaskService(db).create(scenario.iterations[0], TaskCreate(
                project_id=scenario.projects[0], title="Bounded deliverable", effort_hours=2, tags=["agent", "cap:backend-python"],
                assignee_id=capacity.id if capacity else None,
                brief=TaskBrief(goal="Deliver result", scope="One result", verification="Inspect artifact",
                                acceptance_criteria=[BriefCriterion(id="result", text="Correct result")])))
            task_row.start_date, task_row.end_date = frozen_working_day, frozen_working_day + timedelta(days=1)
            await db.commit()
            task_id, task_version = task_row.id, task_row.version
        dispatched = await api.post("/api/agent/assignments", headers=command_headers(pm_key, "dispatch"), json={
            "actor_id": worker_actor.id, "task_id": task_id, "purpose": "execution", "reviewer_profile_id": verifier.profile_id,
            "expected_task_version": task_version})
        assert dispatched.status_code == 201, dispatched.text

        async def begin(assignment_id):
            decision = (await api.get("/api/agent/me/work", headers=worker)).json()
            response = await api.post("/api/agent/me/work/begin", headers=command_headers(worker_key, f"begin-{assignment_id}"),
                                      json={"assignment_id": assignment_id, "queue_revision": decision["queue_revision"],
                                            "lease_seconds": 60, "model": f"runtime-{worker_spec.default_model_binding_key}"})
            assert response.status_code == 200, response.text
            return response.json()

        async def assign(version):
            response = await api.post("/api/agent/assignments", json={"actor_id": verifier.id,
                "task_id": task_id, "expected_task_version": version, "purpose": "verification", "reviewer_profile_id": verifier.profile_id},
                headers=command_headers(pm_key, f"verify-{version}"))
            assert response.status_code == 201, response.text
            return response.json()

        async def submit(begun, payload, pr_url, branch):
            response = await api.post("/api/agent/me/work/submit", headers={
                **worker, "Idempotency-Key": f"submit-{begun['run']['id']}"}, json={
                **payload, "assignment_id": begun["assignment"]["id"], "run_id": begun["run"]["id"],
                "claim_id": begun["claim_id"], "claim_generation": begun["claim_generation"],
                "expected_task_version": begun["task"]["version"], "commit_url": payload["commit_urls"][0],
                "branch_url": f"https://github.com/{REPO}/tree/{branch}", "pr_url": pr_url,
                "observed_model": f"runtime-{worker_spec.default_model_binding_key}"})
            assert response.status_code == 200, response.text
            return response.json()

        begun = await begin(dispatched.json()["id"])
        payload = {
            "criterion_progress": [{"criterion_id": "result", "criterion_revision": 1,
                                    "state": "completed", "evidence": "Inspection of the submitted artifact"}],
            "artifact_links": ["https://example.invalid/output"],
            "commit_urls": [f"https://github.com/{REPO}/commit/{HEAD}"],
            "summary": "Delivered the artifact", "evidence": {"inspection": "Worker observation"},
        }
        if mode == "resubmission":
            previous = await submit(begun, {**payload, "commit_urls": [f"https://github.com/{REPO}/commit/{EARLIER_HEAD}"],
                                            "artifact_links": ["https://example.invalid/previous"]}, EARLIER_PR, "earlier")
            previous_review = await assign(previous["task"]["version"])
            rejected = await api.post("/api/agent/me/reviews/verdict", headers=command_headers(reviewer_key, "return-earlier"),
                                      json={"assignment_id": previous_review["id"], "expected_task_version": previous["task"]["version"],
                                            "verdict": "reject", "reason": "Revise the result", "rework_actor_id": worker_actor.id,
                                            "observed_model": f"runtime-{reviewer_spec.default_model_binding_key}",
                                            "reviewed_candidate_digest": previous_review["review_selection"]["candidate"]["digest"],
                                            "evidence": {"inspection": "Earlier artifact needs revision"}})
            assert rejected.status_code == 200, rejected.text
            begun = await begin(rejected.json()["rework_assignment"]["id"])
        receipt = await submit(begun, payload, PR, "topic")
        task = receipt["task"]
        pr = {"number": 7, "url": PR, "headRefName": "topic", "headRefOid": HEAD,
              "headRepository": {"nameWithOwner": REPO}, "isCrossRepository": False, "isDraft": True,
              "baseRefName": "trunk", "baseRefOid": "b" * 40, "state": "OPEN"}
        submission = {
            "schema_version": 2, "stage": iteration_publish.PENDING, "submission_readback": receipt,
            "submission_payload": payload, "actor_id": worker_actor.id, "assignment_id": begun["assignment"]["id"],
            "run_id": begun["run"]["id"], "instance": "http://test/api", "project_id": task["project_id"],
            "iteration_id": task["iteration_id"], "task_id": task["id"], "repository": REPO,
            "base": "trunk", "base_head": pr["baseRefOid"], "branch": "topic", "head": HEAD, "pr": pr,
        }
        journal = tmp_path / "publication.json"
        journal.write_text(json.dumps(submission))
        version = task["version"]
        initial = await assign(version)
        assignment = initial["id"]
        packet = {
            "candidate": {**{k: submission[k] for k in ("instance", "task_id", "project_id", "iteration_id",
                                                        "repository", "base", "base_head", "branch", "head", "run_id")},
                          "pr_url": PR, "brief_revision": task["brief_revision"],
                          "artifact_revision": task["artifact_revision"], "task_version": version},
            "reviewer_id": verifier.id,
            "verdict": {"assignment_id": assignment, "expected_task_version": version, "verdict": "pass",
                        "observed_model": "runtime-verification-advanced", "evidence": {
                            "criteria": [{"id": "result", "revision": 1, "result": "pass", "note": "Artifact inspected"}],
                            "delivery_trace": {"result": "pass", "note": "Compared commits and PR"}}},
        }
        if strict:
            packet["verdict"]["reviewed_candidate_digest"] = initial["review_selection"]["candidate"]["digest"]
        observed = {"commits": 1, "number": 7, "html_url": PR, "merged": False, "state": "open", "draft": False,
                    "merged_at": None, "merge_commit_sha": "d" * 40,
                    "head": {"repo": {"full_name": REPO}, "ref": "topic", "sha": HEAD},
                    "base": {"repo": {"full_name": REPO}, "ref": "trunk"}}
        earlier_observed = {**observed, "number": 6, "html_url": EARLIER_PR, "state": "closed",
                            "merge_commit_sha": None, "head": {"ref": "earlier", "sha": EARLIER_HEAD,
                                                              "repo": {"full_name": REPO}}}

        def github_response(request):
            assert request.url.host == "api.github.com" and request.method == "GET"
            assert request.headers["Authorization"] == "Bearer disposable-provider-key"
            if request.url.path.endswith("/check-runs"):
                return httpx.Response(200, json={"total_count": 0, "check_runs": []})
            if request.url.path == f"/repos/{REPO}/pulls/7/commits":
                return httpx.Response(200, json=[{"sha": HEAD, "commit": {
                    "author": {"email": "dev@example.invalid"}, "message": "Deliver artifact"}}])
            if request.url.path == f"/repos/{REPO}/pulls/8":
                return httpx.Response(200, json={**observed, "number": 8, "html_url": f"https://github.com/{REPO}/pull/8",
                    "state": "open", "merged": False, "merged_at": None, "merge_commit_sha": None,
                    "head": {"ref": "unrelated", "sha": "9" * 40, "repo": {"full_name": REPO}}})
            if mode == "resubmission" and request.url.path == f"/repos/{REPO}/pulls/6":
                return httpx.Response(200, json=earlier_observed)
            assert request.url.path == f"/repos/{REPO}/pulls/7"
            return httpx.Response(200, json=observed)

        from_runtime = GitHubStatusService.from_runtime
        async def disposable_github(cls, db):
            return await from_runtime(db, transport=httpx.MockTransport(github_response))
        monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(disposable_github))

        def gh_command(self, argv):
            assert argv == ["gh", "api", "--hostname", "github.com", f"repos/{REPO}/pulls/7"]
            return json.dumps(observed)
        monkeypatch.setattr(iteration_review.GitHubCli, "_run", gh_command)
        monkeypatch.setenv("WORKCHORD_BASE_URL", "http://test/api")
        monkeypatch.delenv("WORKCHORD_API_PREFIX", raising=False)
        monkeypatch.setenv("AGENT_API_KEY", reviewer_key)
        review_journal = tmp_path / "review.json"
        args = ["review", "--journal", str(journal), "--review-journal", str(review_journal)]
        assessment_path = tmp_path / "assessment.json"
        assessment_path.write_text(json.dumps(packet))
        fixture = SimpleNamespace(lose_response=False, lose_pm_method=None, race_merge=False, pm_posts=[], posts=[],
                                  server_approval=False, close_posts=[], lose_close=False,
                                  reviewer_key=reviewer_key,
                                  packet=packet, reviewer=reviewer, actor=worker_actor.id, earlier_observed=earlier_observed,
                                  observed=observed, path=review_journal, journal=journal, assessment=assessment_path,
                                  api=api, task=task, pm=pm, coordinator_key=coordinator_key)
        async def merge(*, deliver_event=True):
            observed.update(merged=True, state="closed", draft=False, merged_at="2026-01-20T10:10:00Z",
                            updated_at="2026-01-20T10:10:00Z", merge_commit_sha=MERGE)
            if deliver_event:
                response = await api.post(f"/api/tasks/{task['id']}/github-reconciliation/catch-up", headers=pm)
                assert response.status_code == 200, response.text
                pull, = [row for row in response.json()["pull_requests"] if row["url"] == PR]
                assert pull["state"] == "merged" and not response.json()["accepted"]
                assert pull["submitted_sha"] == HEAD and pull["observed_head_sha"] == observed["head"]["sha"]
        fixture.merge = merge

        async def dispatch(request):
            assert request.url.host == "test"
            if request.url.path == "/api/agent/capabilities" and not fixture.server_approval:
                # The in-process server advertises the non-closing approval; these tests exercise the path of a server that does not.
                live = await api.get(str(request.url), headers=request.headers)
                caps = live.json()
                caps["features"] = [name for name in caps["features"] if name != iteration_review.MERGE_APPROVAL_FEATURE]
                return httpx.Response(live.status_code, json=caps)
            if "X-Admin-API-Key" in request.headers:
                assert request.headers["X-Admin-API-Key"] == coordinator_key and "X-Agent-API-Key" not in request.headers
                assert request.method == "GET" and request.url.path in {
                    f"/api/tasks/{task_id}", f"/api/tasks/{task_id}/timeline/page", "/api/agent/assignments/page"}
            else:
                assert request.headers["X-Agent-API-Key"] in (reviewer_key, pm_key)
            route = request.url.path.removeprefix("/api")
            if request.method in {"PATCH", "POST"}:
                request_record = (route, request.headers["Idempotency-Key"], request.read())
                if route == iteration_review.VERDICT:
                    assert request.headers["X-Agent-API-Key"] == reviewer_key
                    fixture.posts.append(request_record)
                    if fixture.race_merge:
                        fixture.race_merge = False
                        await merge()
                elif route == iteration_review.MERGE_CLOSE:
                    fixture.close_posts.append(request_record)
                else:
                    assert route.startswith("/agent/assignments") and request.headers["X-Agent-API-Key"] == pm_key
                    fixture.pm_posts.append(request_record)
            response = await api.request(request.method, str(request.url), headers=request.headers, content=request.read())
            if request.method == fixture.lose_pm_method:
                fixture.lose_pm_method = None
                assert response.status_code in (200, 201), response.text
                raise httpx.ReadTimeout("Lost PM reply after commit", request=request)
            if route == iteration_review.MERGE_CLOSE and fixture.lose_close:
                fixture.lose_close = False
                assert response.status_code == 200, response.text
                raise httpx.ReadTimeout("Lost close reply after commit", request=request)
            if route == iteration_review.VERDICT and fixture.lose_response:
                fixture.lose_response = False
                assert response.status_code == 200, response.text
                raise httpx.ReadTimeout("Lost reply after commit", request=request)
            return httpx.Response(response.status_code, content=response.content, headers=response.headers)
        loop = asyncio.get_running_loop()
        def sync_send(request):
            return asyncio.run_coroutine_threadsafe(dispatch(request), loop).result(timeout=20)
        monkeypatch.setattr(httpx, "Client", partial(httpx.Client, transport=httpx.MockTransport(sync_send)))
        monkeypatch.delenv("WORKCHORD_ADMIN_API_KEY")
        get_settings.cache_clear()
        async def readback():
            with monkeypatch.context() as patch:
                patch.setenv("WORKCHORD_ADMIN_API_KEY", coordinator_key)
                patch.delenv("AGENT_API_KEY")
                get_settings.cache_clear()
                try:
                    return await asyncio.to_thread(iteration_publish.main, ["coordinator-readback", "--journal", str(journal)])
                finally:
                    get_settings.cache_clear()
        fixture.readback = readback

        async def run(*, assess=False, authorize=True, require_guard=False):
            argv = [*args]
            if require_guard:
                argv.append("--require-server-approval")
            if assess:
                argv += ["--assessment", str(assessment_path)]
            if authorize:
                argv.append("--authorize-verdict")
            return await asyncio.to_thread(iteration_publish.main, argv)
        fixture.run = run
        fixture.assign = assign
        async def coordinator(command):
            with monkeypatch.context() as patch:
                patch.setenv("AGENT_API_KEY", pm_key)
                return await asyncio.to_thread(iteration_publish.main, [command, *args[1:]])
        fixture.status = partial(coordinator, "review-status")
        fixture.renew = partial(coordinator, "review-renew")
        async def restart():
            ctx = multiprocessing.get_context("spawn")
            parent, child = ctx.Pipe()
            process = ctx.Process(target=restarted_reviewer, args=(child, [*args, "--authorize-verdict"], observed))
            process.start()
            child.close()
            with parent:
                try:
                    while await asyncio.to_thread(parent.poll, 30):
                        message = parent.recv()
                        if isinstance(message, int):
                            return message
                        method, url, headers, content = message
                        response = await dispatch(httpx.Request(method, url, headers=headers, content=content))
                        parent.send((response.status_code, response.content))
                    pytest.fail("Reviewer did not finish after restart")
                finally:
                    await asyncio.to_thread(process.join, 5)
                    if process.is_alive():
                        process.terminate()
                        process.join()
                    process.close()
        fixture.restart = restart
        fixture.record = lambda: json.loads(review_journal.read_text())
        yield fixture


@pytest.fixture
async def delivery(submitted_delivery):
    assert await submitted_delivery.readback() == 0
    return submitted_delivery


@pytest.mark.parametrize("submitted_delivery", ["supervised", "publisher-policy"], indirect=True)
@pytest.mark.parametrize("merge_first", [False, True])
async def test_review_and_merge_replay(delivery, merge_first):
    f = delivery
    if merge_first:
        await f.merge()
        assert await f.run() == 2 and "assessment" not in f.record()
        assert await f.run(assess=True) == 2 and not f.posts
    else:
        f.observed["draft"] = True
        assert await f.run(assess=True) == 2
        assert f.record()["assessment"] == f.packet and not f.posts
        f.observed["draft"] = False
        assert await f.run() == 2 and not f.posts
        await f.merge()
        assert await f.run() == 2 and not f.posts
    stale = await f.api.post("/api/agent/me/reviews/verdict", json=f.packet["verdict"],
                             headers=command_headers(f.reviewer["X-Agent-API-Key"], "stale-verdict"))
    assert stale.status_code == 409 and "stale" in stale.text
    f.lose_pm_method = "PATCH" if merge_first else "POST"
    assert await f.renew() == 2
    assert await f.renew() == 0
    live_queue = await f.api.get("/api/agent/me/reviews", headers=f.reviewer)
    replacement = live_queue.json()["items"][0]["assignment"]
    assert len(f.pm_posts) == 2
    assert f.pm_posts[0][0] == f"/agent/assignments/{f.packet['verdict']['assignment_id']}"
    assert f.pm_posts[1][0] == "/agent/assignments"
    assert replacement["state"] == "queued" and replacement["id"] != f.packet["verdict"]["assignment_id"]
    f.lose_response = True
    assert await f.run() == 2
    assert "request" in f.record() and "verdict_receipt" not in f.record()
    # The default verifier has lost live context once the command commits.
    assert await f.restart() == 2
    assert len(f.posts) == 2 and f.posts[0] == f.posts[1]
    assert await f.status() == 0
    result = f.record()
    assert [entry["status"] for entry in result["attempts"]] == ["response_unknown", 200]
    assert result["assessment"] == f.packet and result["outcome"] == "accepted"
    assert result["request"]["body"]["assignment_id"] == replacement["id"]
    assert result["request"]["body"]["expected_task_version"] == replacement["task_version"]
    if replacement["review_selection"]:
        reviewed = result["request"]["body"]["reviewed_candidate_digest"]
        assert reviewed == replacement["review_selection"]["candidate"]["digest"]
        assert reviewed != f.packet["verdict"]["reviewed_candidate_digest"]
    assert result["provider_revision_versions"] == [replacement["task_version"]]
    assert result["verified_merge"]["merge_commit_sha"] == MERGE != HEAD
    assert result["verdict_receipt"]["task"]["is_accepted"] is True
    assert await f.run() == 2 and await f.status() == 0 and f.record() == result and len(f.posts) == 2
    path = f"/api/tasks/{f.task['id']}"
    assert (await f.api.get(path, headers=f.reviewer)).status_code == 403
    assert (await f.api.get(f"/api/agent/tasks/{f.task['id']}/context", params={"assignment_id": replacement["id"]},
                            headers=f.reviewer)).status_code == 403
    timeline = (await f.api.get(path + "/timeline", headers=f.pm)).json()["items"]
    assert sum(item["title"] == "agent.verification_verdict" for item in timeline) == 1
    assert sum(item["item_type"] == "status_log" and item["payload"].get("to_status") == "closed" for item in timeline) == 1
    assert sum(item["title"] == "github_pr_merged" for item in timeline) == 1
    # Another observation of the same head can advance the version and preserve acceptance.
    refresh = await f.api.post(path + "/github-reconciliation/catch-up", headers=f.pm)
    assert refresh.status_code == 200 and refresh.json()["accepted"] is True
    assert await f.status() == 0 and f.record() == result
    receipt_task = (await f.api.get(path, headers=f.pm)).json()
    assert receipt_task["version"] > result["verdict_receipt"]["task"]["version"]
    # A material change leaves the old Closed receipt in place.
    response = await f.api.put(path, json={"title": "Changed deliverable", "expected_version": receipt_task["version"]},
                               headers=f.pm)
    assert response.status_code == 200, response.text
    assert (await f.api.get(path + "/github-reconciliation", headers=f.pm)).json()["accepted"] is False
    assert await f.run() == 2 and await f.status() == 2 and f.record() == result and len(f.posts) == 2


@pytest.mark.parametrize("ingress", ["catch-up", "webhook"])
async def test_merge_before_coordinator_readback_and_duplicate_replay(submitted_delivery, ingress):
    f = submitted_delivery
    original = json.loads(f.journal.read_text())
    version = original["submission_readback"]["task"]["version"]
    path = f"/api/tasks/{f.task['id']}"
    await f.merge(deliver_event=False)
    webhook_body, webhook_headers = signed_merge(f.observed)

    async def ingest():
        if ingress == "webhook":
            response = await f.api.post("/api/github/webhooks", content=webhook_body, headers=webhook_headers)
            assert response.status_code == 200 and response.json()["matched"], response.text
            assert response.json()["task_id"] == f.task["id"]
        else:
            response = await f.api.post(path + "/github-reconciliation/catch-up", headers=f.pm)
            assert response.status_code == 200 and response.json()["pull_requests"][0]["state"] == "merged"

    if ingress == "webhook":
        refused = await f.api.post("/api/github/webhooks", content=webhook_body,
                                   headers={**webhook_headers, "X-Hub-Signature-256": "sha256=invalid"})
        assert refused.status_code == 401
    await ingest()
    current = (await f.api.get(path, headers=f.pm)).json()
    assert current["version"] == version + 1 and current["status"] == "resolved"
    assert not current["is_accepted"] and not f.path.exists()
    assert await f.readback() == 0
    verified = json.loads(f.journal.read_text())
    assert verified["stage"] == iteration_publish.VERIFIED
    assert verified["coordinator_readback"]["version"] == current["version"]
    assert verified == {**original, "stage": iteration_publish.VERIFIED,
                        "coordinator_readback": verified["coordinator_readback"]}

    assert await f.run(assess=True) == 2 and f.record()["assessment"] == f.packet and not f.posts
    assert await f.renew() == 0
    f.lose_response = True
    assert await f.run() == 2 and f.record()["attempts"][-1]["status"] == "response_unknown"
    assert await f.restart() == 2 and f.posts[0] == f.posts[1]
    assert await f.status() == 0
    result = f.record()
    assert result["outcome"] == "accepted" and result["assessment"] == f.packet
    assert result["candidate"]["task_version"] == version
    assert result["request"]["body"]["expected_task_version"] == current["version"]
    assert result["verified_merge"]["head"] == HEAD and result["verified_merge"]["merge_commit_sha"] == MERGE
    await ingest()
    assert await f.run() == 2 and await f.status() == 0 and len(f.posts) == 2
    assert f.record() == result and json.loads(f.journal.read_text()) == verified
    timeline = (await f.api.get(path + "/timeline", headers=f.pm)).json()["items"]
    assert sum(item["title"] == "agent.verification_verdict" for item in timeline) == 1
    assert sum(item["title"] == "github_pr_merged" for item in timeline) == 1
    assert sum(item["item_type"] == "status_log" and item["payload"].get("to_status") == "closed" for item in timeline) == 1


@pytest.mark.parametrize("submitted_delivery", ["resubmission"], indirect=True)
@pytest.mark.parametrize("merge_first", [False, True], ids=["assess-first", "catch-up-first"])
async def test_resubmission_batch_replay(submitted_delivery, merge_first):
    f = submitted_delivery
    original = json.loads(f.journal.read_text())
    path = f"/api/tasks/{f.task['id']}"
    links = {row["url"]: row["id"] for row in f.task["external_links"]}
    if not merge_first:
        assert await f.readback() == 0
        assert await f.run(assess=True) == 2 and f.record()["assessment"] == f.packet and not f.posts

    await f.merge(deliver_event=False)
    content, headers = signed_merge(f.observed)

    async def webhook():
        response = await f.api.post("/api/github/webhooks", content=content, headers=headers)
        assert response.status_code == 200 and response.json()["external_link_id"] == links[PR]

    if not merge_first:
        await webhook()
    response = await f.api.post(path + "/github-reconciliation/catch-up", headers=f.pm)
    assert response.status_code == 200, response.text
    view = (await f.api.get(path + "/github-reconciliation", headers=f.pm)).json()
    pulls = {row["url"]: row for row in view["pull_requests"]}
    assert set(pulls) == {EARLIER_PR, PR}
    assert pulls[EARLIER_PR]["state"] == "closed_unmerged" and pulls[EARLIER_PR]["submitted_sha"] == EARLIER_HEAD
    assert pulls[PR]["state"] == "merged" and pulls[PR]["submitted_sha"] == HEAD
    assert pulls[PR]["submissions"][-1]["run_id"] == original["run_id"]
    assert pulls[EARLIER_PR]["submissions"][-1]["run_id"] != original["run_id"]
    assert view["accepted"] is False

    assert await f.readback() == 0
    verified = json.loads(f.journal.read_text())
    assert verified["submission_readback"] == original["submission_readback"]
    observation = verified["coordinator_readback"]
    events = observation["provider_revision_events"]
    if merge_first:
        batch, = events
        await webhook()
    else:
        single, batch = events
        assert single["payload"]["details"]["external_link_id"] == links[PR]
    assert batch["payload"]["details"]["external_link_ids"] == [links[EARLIER_PR], links[PR]]
    assert observation["version"] == f.task["version"] + len(events)
    assert await f.run(assess=merge_first) == 2 and f.record()["assessment"] == f.packet and not f.posts
    assert await f.renew() == 0
    f.lose_response = True
    assert await f.run() == 2 and f.record()["attempts"][-1]["status"] == "response_unknown"
    assert await f.restart() == 2 and len(f.posts) == 2 and f.posts[0] == f.posts[1]
    assert await f.status() == 0
    accepted = f.record()
    assert accepted["outcome"] == "accepted" and accepted["assessment"] == f.packet
    assert accepted["candidate"]["task_version"] == f.task["version"]
    assert accepted["provider_revision_versions"] == [f.task["version"] + 1, f.task["version"] + 2]
    assert accepted["request"]["body"]["expected_task_version"] == f.task["version"] + 2
    assert accepted["verified_merge"] == {"state": "merged", "matches": True, "pr_url": PR, "head": HEAD,
        "target": "trunk", "merged_at": f.observed["merged_at"], "merge_commit_sha": MERGE}
    duplicate = await f.api.post(path + "/github-reconciliation/catch-up", headers=f.pm)
    assert duplicate.status_code == 200 and duplicate.json()["accepted"] is True
    assert await f.status() == 0 and f.record() == accepted
    timeline = (await f.api.get(path + "/timeline", headers=f.pm)).json()["items"]
    assert sum(row["title"] == "agent.verification_verdict" and row["payload"]["verdict"] == "pass" for row in timeline) == 1
    assert sum(row["title"] == "github_pr_merged" for row in timeline) == 1
    assert sum(row["item_type"] == "status_log" and row["payload"].get("to_status") == "closed" for row in timeline) == 1


@pytest.mark.parametrize("submitted_delivery", ["resubmission"], indirect=True)
@pytest.mark.parametrize("change", ["new-link", "historical-refresh", "historical-evidence", "task-edit"])
async def test_resubmission_batch_holds_intervening_change(delivery, change):
    f = delivery
    original = json.loads(f.journal.read_text())["submission_readback"]
    path = f"/api/tasks/{f.task['id']}"
    historical, = [row for row in f.task["external_links"] if row["url"] == EARLIER_PR]
    assert await f.run(assess=True) == 2 and f.record()["assessment"] == f.packet
    if change == "new-link":
        response = await f.api.post(path + "/external-links/github", headers=f.pm,
                                    json={"url": f"https://github.com/{REPO}/pull/8"})
        assert response.status_code == 201, response.text
    elif change == "historical-refresh":
        response = await f.api.post(f"/api/external-links/{historical['id']}/refresh-github", headers=f.pm)
        assert response.status_code == 200 and response.json()["status"] == "closed"
    elif change == "historical-evidence":
        response = await f.api.put(f"/api/external-links/{historical['id']}", headers=f.pm,
                                   json={"metadata_json": {**historical["metadata_json"], "evidence": "edited"}})
        assert response.status_code == 200, response.text
    else:
        response = await f.api.put(path, headers=f.pm, json={"expected_version": f.task["version"], "title": "Revised result"})
        assert response.status_code == 200, response.text
    await f.merge()
    assert await f.renew() == 2 and await f.run() == 2 and not f.posts and not f.pm_posts
    assert await f.readback() == 2
    saved = json.loads(f.journal.read_text())
    assert saved["stage"] == iteration_publish.STALE and saved["submission_readback"] == original
    view = (await f.api.get(path + "/github-reconciliation", headers=f.pm)).json()
    assert view["task_status"] == "resolved" and view["accepted"] is False
    if change == "new-link":
        assert {row["url"]: row["state"] for row in view["pull_requests"]} == {
            EARLIER_PR: "closed_unmerged", PR: "merged", f"https://github.com/{REPO}/pull/8": "open"}


@pytest.mark.parametrize("submitted_delivery", ["resubmission"], indirect=True)
async def test_batch_cannot_substitute_an_earlier_merge(delivery):
    f = delivery
    f.earlier_observed.update(merged=True, merged_at="2026-01-20T10:05:00Z", merge_commit_sha="e" * 40)
    path = f"/api/tasks/{f.task['id']}/github-reconciliation"
    response = await f.api.post(path + "/catch-up", headers=f.pm)
    assert response.status_code == 200, response.text
    pulls = {row["url"]: row for row in response.json()["pull_requests"]}
    assert pulls[EARLIER_PR]["state"] == "merged" and pulls[PR]["state"] == "open"
    assert await f.readback() == 0 and await f.run(assess=True) == 2
    assert f.record()["assessment"] == f.packet and not f.posts
    # A direct provider read now sees the new merge, while WorkChord has only the old one.
    await f.merge(deliver_event=False)
    assert await f.renew() == 2 and await f.run() == 2 and not f.posts and not f.pm_posts
    await f.merge()
    f.observed["merge_commit_sha"] = f.earlier_observed["merge_commit_sha"]
    assert await f.renew() == 2 and await f.run() == 2 and not f.posts and not f.pm_posts
    assert (await f.api.get(path, headers=f.pm)).json()["accepted"] is False


@pytest.mark.parametrize("submitted_delivery", ["resubmission"], indirect=True)
async def test_retained_batch_rechecks_link_identity_and_submission_evidence(submitted_delivery, capsys):
    f = submitted_delivery
    await f.merge()
    assert await f.readback() == 0
    journal = f.journal.read_text()

    async def check_hold(edited):
        f.journal.write_text(json.dumps(edited))
        assert await f.run(assess=True) == 2 and not f.path.exists() and not f.posts
        assert "lacks a matching coordinator observation" in capsys.readouterr().err

    links = {row["url"]: row["id"] for row in f.task["external_links"]}
    historical, current = links[EARLIER_PR], links[PR]
    commit = links[f"https://github.com/{REPO}/commit/{HEAD}"]
    for ids in ([historical], [current, current], [current, commit], [current, "unknown"], [current, 9999]):
        edited = json.loads(journal)
        event, = edited["coordinator_readback"]["provider_revision_events"]
        event["payload"]["details"]["external_link_ids"] = ids
        await check_hold(edited)

    for field, replacement in (("id", 9999), ("external_key", "other#6"), ("url", PR),
                               ("metadata_json", {"number": 8}), ("metadata_json", {"evidence": "changed"})):
        edited = json.loads(journal)
        earlier, = [row for row in edited["coordinator_readback"]["task"]["external_links"] if row["url"] == EARLIER_PR]
        if field == "metadata_json":
            earlier[field].update(replacement)
        else:
            earlier[field] = replacement
        await check_hold(edited)

    edited = json.loads(journal)
    edited["coordinator_readback"]["task"]["progress"]["criteria"][0]["evidence"] = "Changed criterion result"
    await check_hold(edited)
    f.journal.write_text(journal)
    assert await f.run(assess=True) == 2 and f.record()["assessment"] == f.packet


async def test_review_requires_retained_attribution_for_every_coordinator_revision(submitted_delivery, capsys):
    f = submitted_delivery
    await f.merge()
    await f.merge()
    assert await f.readback() == 0
    verified = json.loads(f.journal.read_text())
    observation = verified["coordinator_readback"]
    first, second = observation["provider_revision_events"]
    assert [row["payload"]["version"] for row in (first, second)] == [f.task["version"] + 1, f.task["version"] + 2]
    assert first["payload"]["details"]["external_link_ids"] == second["payload"]["details"]["external_link_ids"]
    capsys.readouterr()
    for events in ([second], [first, first], [first, {**second, "actor_type": "agent"}],
                   [first, {**second, "payload": {**second["payload"], "details": {"external_link_ids": [9999]}}}]):
        f.journal.write_text(json.dumps({**verified, "coordinator_readback": {**observation, "provider_revision_events": events}}))
        assert await f.run(assess=True) == 2 and not f.path.exists() and not f.posts
        assert "lacks a matching coordinator observation" in capsys.readouterr().err
    assert await f.readback() == 0 and await f.run(assess=True) == 2
    assert f.record()["assessment"] == f.packet


@pytest.mark.parametrize("drift", ["material", "reverted", "head", "target"])
async def test_coordinator_holds_drift_before_first_readback(submitted_delivery, drift):
    f = submitted_delivery
    original = json.loads(f.journal.read_text())
    path = f"/api/tasks/{f.task['id']}"
    if drift in {"material", "reverted"}:
        changed = await f.api.put(path, headers=f.pm, json={"title": "Revised deliverable", "expected_version": f.task["version"]})
        assert changed.status_code == 200
        if drift == "reverted":
            restored = await f.api.put(path, headers=f.pm, json={
                "title": f.task["title"], "expected_version": changed.json()["version"]})
            assert restored.status_code == 200
    elif drift == "head":
        f.observed["head"]["sha"] = "e" * 40
    else:
        f.observed["base"]["ref"] = "other-target"
    await f.merge()
    assert await f.readback() == 2
    saved = json.loads(f.journal.read_text())
    assert saved["stage"] == iteration_publish.STALE and saved["submission_readback"] == original["submission_readback"]
    assert await f.run(assess=True) == 2 and not f.path.exists() and not f.posts


async def test_first_assessment_reads_a_verification_assignment_issued_after_merge(delivery):
    f = delivery
    await f.merge()
    actor = (await f.api.get("/api/agent/capabilities", headers=f.reviewer)).json()["actor"]
    old_id = f.packet["verdict"]["assignment_id"]
    released = await f.api.patch(f"/api/agent/assignments/{old_id}",
        headers=command_headers(f.pm["X-Agent-API-Key"], "release-stale"),
        json={"state": "cancelled", "expected_queue_revision": actor["queue_revision"]})
    assert released.status_code == 200, released.text
    task = (await f.api.get(f"/api/tasks/{f.task['id']}", headers=f.pm)).json()
    current = await f.assign(task["version"])
    context = await f.api.get(f"/api/agent/tasks/{task['id']}/context", headers=f.reviewer,
                              params={"assignment_id": current["id"]})
    assert context.status_code == 200 and context.json()["assignment"]["task_version"] == task["version"]
    f.packet["verdict"].update(assignment_id=current["id"], expected_task_version=task["version"])
    f.assessment.write_text(json.dumps(f.packet))
    assert not f.path.exists() and task["version"] > f.packet["candidate"]["task_version"]
    assert await f.run(assess=True) == 2 and await f.status() == 0
    assert f.record()["assessment"] == f.packet and len(f.posts) == 1 and not f.pm_posts


async def test_new_provider_event_racing_verdict_requires_another_current_fence(delivery):
    f = delivery
    assert await f.run(assess=True) == 2
    await f.merge()
    assert await f.renew() == 0
    f.race_merge = True
    assert await f.run() == 2
    refused = f.record()
    assert refused["attempts"][-1]["status"] == 409 and "verdict_receipt" not in refused
    assert await f.renew() == 0
    assert await f.run() == 2 and await f.status() == 0
    final = f.record()
    assert final["assessment"] == f.packet and final["refused_requests"] == [refused["request"]]
    assert final["request"]["key"] != refused["request"]["key"]
    assert len(final["provider_revision_versions"]) == 2


async def test_provider_merge_without_workchord_ingestion_remains_pending(delivery):
    f = delivery
    assert await f.run(assess=True) == 2
    await f.merge(deliver_event=False)
    assert await f.run() == 2 and await f.renew() == 2
    assert not f.posts and not f.pm_posts and f.record()["assessment"] == f.packet
    view = await f.api.get(f"/api/tasks/{f.task['id']}/github-reconciliation", headers=f.pm)
    assert view.json()["accepted"] is False and view.json()["pull_requests"][0]["merged"] is False


async def test_visible_queued_owner_with_changed_queue_fence_is_preserved(delivery):
    f = delivery
    assert await f.run(assess=True) == 2
    await f.merge()
    # PM cancellation always requires the reviewer's queue revision.
    assignment_id = f.packet["verdict"]["assignment_id"]
    caps = (await f.api.get("/api/agent/capabilities", headers=f.reviewer)).json()
    response = await f.api.patch(f"/api/agent/assignments/{assignment_id}", headers=command_headers(
        f.pm["X-Agent-API-Key"], "outdated-queue"), json={"state": "cancelled",
        "expected_queue_revision": caps["actor"]["queue_revision"] - 1})
    assert response.status_code == 409
    queue = (await f.api.get("/api/agent/me/reviews", headers=f.reviewer)).json()["items"]
    assert queue[0]["assignment"]["id"] == assignment_id and queue[0]["assignment"]["state"] == "queued"
    assert await f.run() == 2 and not f.posts
    reordered = await f.api.patch(f"/api/agent/assignments/{assignment_id}",
        headers=command_headers(f.pm["X-Agent-API-Key"], "reorder-queue"),
        json={"queue_rank": 73, "expected_queue_revision": caps["actor"]["queue_revision"]})
    assert reordered.status_code == 200 and reordered.json()["queue_rank"] == 73
    assert await f.renew() == 0
    renewed, = (await f.api.get("/api/agent/me/reviews", headers=f.reviewer)).json()["items"]
    assert renewed["assignment"]["id"] != assignment_id and renewed["assignment"]["queue_rank"] == 73


async def test_closed_unmerged_and_changed_head_require_reconciliation(delivery):
    f = delivery
    assert await f.run(assess=True) == 2
    f.observed["state"] = "closed"
    assert await f.run() == 2 and not f.posts
    assert f.record()["observations"][-1]["provider"]["merge_commit_sha"] is None
    f.observed["head"]["sha"] = "e" * 40
    await f.merge()
    assert await f.run() == 2 and not f.posts
    assert f.record()["observations"][-1]["provider"]["matches"] is False
    f.observed["head"]["sha"] = HEAD
    assert await f.run() == 2 and not f.posts
    assert (await f.api.get(f"/api/tasks/{f.task['id']}", headers=f.pm)).json()["status"] == "resolved"


async def test_provider_states_recorded_by_workchord_keep_review_pending(delivery):
    f = delivery
    path = f"/api/tasks/{f.task['id']}/github-reconciliation"
    states = [("draft", "open", True, HEAD), ("open", "open", False, HEAD),
              ("closed_unmerged", "closed", False, HEAD), ("open", "open", False, "e" * 40)]
    for minute, (state, github_state, draft, head) in enumerate(states):
        f.observed.update(state=github_state, draft=draft, updated_at=f"2026-01-20T10:0{minute}:00Z")
        f.observed["head"]["sha"] = head
        response = await f.api.post(path + "/catch-up", headers=f.pm)
        assert response.status_code == 200, response.text
        view = response.json()
        pull, = view["pull_requests"]
        assert view["task_status"] == "resolved" and view["accepted"] is False
        assert pull["state"] == state and pull["observed_head_sha"] == head and pull["submitted_sha"] == HEAD
        assert await f.run(assess=True) == 2
        assert f.record()["assessment"] == f.packet and not f.posts
        last = f.record()["observations"][-1]["provider"]
        assert last["state"] == state and last["matches"] is (head == HEAD)
    assert "head_differs_from_submission" in pull["differences"]


async def test_unavailable_server_approval_holds_without_posting(delivery):
    f = delivery
    caps = (await f.api.get("/api/agent/capabilities", headers=f.reviewer)).json()
    assert "verification-v1" in caps["features"] and "github-reconciliation-v1" in caps["features"]
    assert await f.run(assess=True, require_guard=True) == 2 and not f.posts
    assert await f.run(assess=True) == 2 and f.record()["assessment"] == f.packet and not f.posts


async def test_material_change_before_renewal_requires_fresh_assessment(delivery):
    f = delivery
    assert await f.run(assess=True) == 2
    path = f"/api/tasks/{f.task['id']}"
    changed = await f.api.put(path, headers=f.pm, json={"title": "Revised title", "expected_version": f.task["version"]})
    assert changed.status_code == 200, changed.text
    await f.merge()
    assert await f.renew() == 2 and not f.pm_posts
    assert await f.run() == 2 and not f.posts
    assert f.record()["assessment"] == f.packet and (await f.api.get(path, headers=f.pm)).json()["status"] == "resolved"


async def test_rejection_routes_back_to_submitting_worker(delivery):
    f = delivery
    f.packet["verdict"].update(verdict="reject", reason="Missing artifact", rework_actor_id=f.actor)
    f.packet["verdict"]["evidence"]["criteria"][0].update(result="fail", note="Artifact missing")
    f.assessment.write_text(json.dumps(f.packet))
    f.lose_response = True
    assert await f.run(assess=True) == 2
    assert await f.run() == 2 and await f.status() == 0
    assert len(f.posts) == 2 and f.posts[0] == f.posts[1]
    result = f.record()
    assert result["outcome"] == "rework_requested"
    assert result["verdict_receipt"]["task"]["status"] == "active"
    assert result["verdict_receipt"]["rework_assignment"]["actor_id"] == f.actor


@pytest.mark.parametrize("fault", ["target", "fork", "pr", "missing_merge_commit", "reviewer", "criterion", "task_version"])
async def test_misbound_approval_cannot_close(delivery, fault):
    f = delivery
    await f.merge()
    if fault == "target":
        f.observed["base"]["ref"] = "another-target"
    elif fault == "fork":
        f.observed["head"]["repo"]["full_name"] = "fork/delivery"
    elif fault == "pr":
        f.observed["number"] = 8
    elif fault == "missing_merge_commit":
        f.observed["merge_commit_sha"] = None
    elif fault == "reviewer":
        f.packet["reviewer_id"] = f.actor
    elif fault == "criterion":
        f.packet["verdict"]["evidence"]["criteria"][0]["revision"] += 1
    else:
        f.packet["verdict"]["expected_task_version"] += 1
    f.assessment.write_text(json.dumps(f.packet))
    assert await f.run(assess=True) == 2
    assert not f.posts
    assert (await f.api.get(f"/api/tasks/{f.task['id']}")).json()["status"] == "resolved"


@pytest.mark.parametrize("server_version", ["1.11.0", "1.12.0"], ids=["release-compatibility", "advertised"])
async def test_review_path_follows_live_capabilities(delivery, monkeypatch, server_version, capsys):
    f = delivery
    monkeypatch.setattr(app, "version", server_version)
    with monkeypatch.context() as patch:
        patch.setattr(iteration_review, "REVIEW_FEATURES", {*iteration_review.REVIEW_FEATURES, "unadvertised-v1"})
        assert await f.run(assess=True) == 2 and not f.path.exists() and not f.posts
        assert "does not advertise the verification features" in capsys.readouterr().err
    assert await f.run(assess=True, require_guard=True) == 2 and not f.path.exists() and not f.posts
    assert "non-closing pre-merge approval" in capsys.readouterr().err
    await f.merge()
    assert await f.run(assess=True) == 2 and not f.posts
    assert f.record()["review_path"] == iteration_review.VERDICT_AFTER_MERGE
    assert f.record()["server_version"] == server_version
    assert await f.renew() == 0
    assert await f.run() == 2 and await f.status() == 0
    result = f.record()
    assert result["outcome"] == "accepted" and len(f.posts) == 1
    timeline = (await f.api.get(f"/api/tasks/{f.task['id']}/timeline", headers=f.pm)).json()["items"]
    assert sum(item["item_type"] == "status_log" and item["payload"].get("to_status") == "closed" for item in timeline) == 1
    # A journal recorded on another path is never resumed on this one.
    f.path.write_text(json.dumps({**result, "review_path": "server-approval"}))
    assert await f.run() == 2 and len(f.posts) == 1
    assert "different review path" in capsys.readouterr().err


async def _guard(f, monkeypatch, fields, submission, authorization):
    """Run the merge guard as the coordinator, with its own admin-scoped WorkChord read."""
    from app.cli import iteration_supervisor

    with monkeypatch.context() as patch:
        patch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
        get_settings.cache_clear()
        try:
            client = iteration_publish.CoordinatorReadbackClient("http://test/api", f.coordinator_key)
            return await asyncio.to_thread(iteration_supervisor._independent_review, fields, submission,
                                           authorization, lambda: client)
        finally:
            get_settings.cache_clear()


async def test_pre_merge_approval_binds_the_merge_guard(delivery, tmp_path, monkeypatch):
    f = delivery
    submission = json.loads(f.journal.read_text())
    authorization = tmp_path / "merge-authorization.json"

    def guard(**fields):
        return _guard(f, monkeypatch, fields, submission, authorization)

    f.observed["draft"] = True
    assert await f.run(assess=True) == 2 and "pre_merge_approval" not in f.record()
    with pytest.raises(iteration_publish.Hold, match="lacks a passing pre-merge assessment"):
        await guard(review_journal=f.path.name)
    f.observed["draft"] = False
    assert await f.run() == 2 and not f.posts
    approval = f.record()["pre_merge_approval"]
    assert approval["provider"]["state"] == "open" and approval["provider"]["head"] == HEAD
    bound = await guard(review_journal=f.path.name)
    assert bound == {"independent_review_sha256": iteration_publish.digest(f.packet),
                     "reviewer_id": f.packet["reviewer_id"]}
    assert await guard(review_journal=str(f.path)) == bound
    with pytest.raises(iteration_publish.Hold, match="not both"):
        await guard(review_journal=f.path.name, independent_review="Free text")
    assert (await guard(independent_review="Retained review"))["independent_review_sha256"] == iteration_publish.digest(
        "Retained review")
    # A reviewer journal for another submission cannot authorize this merge.
    with pytest.raises(iteration_publish.Hold, match="lacks a passing pre-merge assessment"):
        await _guard(f, monkeypatch, {"review_journal": f.path.name}, {**submission, "submission_readback": {
            **submission["submission_readback"], "changed": True}}, authorization)
    # A changed head withdraws the approval; acceptance stays pending.
    f.observed["head"]["sha"] = "e" * 40
    assert await f.run() == 2 and not f.posts
    with pytest.raises(iteration_publish.Hold, match="lacks a passing pre-merge assessment"):
        await guard(review_journal=f.path.name)
    assert (await f.api.get(f"/api/tasks/{f.task['id']}", headers=f.pm)).json()["status"] == "resolved"


@pytest.mark.parametrize("forgery", ["unknown-reviewer", "unknown-assignment",
                                     "released-assignment"])
async def test_forged_review_journal_cannot_authorize_a_merge(delivery, tmp_path, monkeypatch, forgery):
    f = delivery
    submission = json.loads(f.journal.read_text())
    authorization = tmp_path / "merge-authorization.json"
    assert await f.run(assess=True) == 2 and "pre_merge_approval" in f.record()
    genuine = f.record()
    assert await _guard(f, monkeypatch, {"review_journal": f.path.name}, submission, authorization)
    # A hand-written journal: self-consistent, but naming a reviewer or assignment the server never assigned.
    forged = json.loads(json.dumps(genuine))
    packet = forged["assessment"]
    if forgery == "unknown-reviewer":
        forged["reviewer_id"] = packet["reviewer_id"] = 987654
    elif forgery == "unknown-assignment":
        packet["verdict"]["assignment_id"] = 987654
    else:
        assignment_id = packet["verdict"]["assignment_id"]
        caps = (await f.api.get("/api/agent/capabilities", headers=f.reviewer)).json()
        released = await f.api.patch(f"/api/agent/assignments/{assignment_id}",
            headers=command_headers(f.pm["X-Agent-API-Key"], "release-before-merge"),
            json={"state": "cancelled", "expected_queue_revision": caps["actor"]["queue_revision"]})
        assert released.status_code == 200, released.text
    forged["pre_merge_approval"]["assessment_sha256"] = iteration_publish.digest(packet)
    forged_path = tmp_path / "forged-review.json"
    forged_path.write_text(json.dumps(forged))
    with pytest.raises(iteration_publish.Hold, match="does not confirm the journal's reviewer"):
        await _guard(f, monkeypatch, {"review_journal": str(forged_path)}, submission, authorization)
    # The worker's own actor is rejected before any server read.
    worker_owned = {**forged, "reviewer_id": f.actor, "assessment": {**packet, "reviewer_id": f.actor}}
    worker_owned["pre_merge_approval"] = {**forged["pre_merge_approval"],
                                          "assessment_sha256": iteration_publish.digest(worker_owned["assessment"])}
    forged_path.write_text(json.dumps(worker_owned))
    with pytest.raises(iteration_publish.Hold):
        await _guard(f, monkeypatch, {"review_journal": str(forged_path)}, submission, authorization)


@pytest.mark.parametrize("beside", [True, False])
async def test_resumed_merge_checks_the_reviewer_again_after_waiting_for_hosted_checks(delivery, tmp_path, monkeypatch, beside):
    from contextlib import ExitStack

    from app.cli import iteration_supervisor

    f = delivery
    assert await f.run(assess=True) == 2 and "pre_merge_approval" in f.record()
    record = json.loads(f.journal.read_text())
    record["supervisor"] = {"schema_version": 1, "operations": {}, "last_receipt": None,
                            "required_ci_checks": ["Backend"], "fence": {}}
    f.journal.write_text(json.dumps(record))
    scope = {key: record[key] for key in ("instance", "project_id", "iteration_id", "task_id", "assignment_id",
                                          "run_id", "repository", "base", "base_head", "head")}
    named = f.path.name
    if not beside:
        elsewhere = tmp_path.parent / REVIEWS / "review.json"
        elsewhere.parent.mkdir()
        elsewhere.write_bytes(f.path.read_bytes())
        named = str(elsewhere)
    authorization = tmp_path / "merge-authorization.json"
    authorization.write_text(json.dumps({**scope, "authorized": True, "action": "github.pull_request.merge",
        "pr_number": 7, "task_version": record["coordinator_readback"]["version"], "review_journal": named}))
    merges = []
    provider = SimpleNamespace(
        checks_ready=False, pull_request_for_merge=lambda repository, number: {**record["pr"], "isDraft": False},
        current_base=lambda repository, base: record["base_head"],
        required_checks_passed=lambda repository, number, required: provider.checks_ready,
        merge_exact=lambda *target: merges.append(target))

    async def resume(**authorized):
        def merge():
            journal = iteration_supervisor.Journal(f.journal, json.loads(f.journal.read_text()))
            with ExitStack() as resources:
                iteration_supervisor._merge(provider, journal, None, resources, **authorized)
        with monkeypatch.context() as patch:
            patch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
            get_settings.cache_clear()
            try:
                await asyncio.to_thread(merge)
            finally:
                get_settings.cache_clear()

    with pytest.raises(iteration_publish.Hold, match="Required hosted checks"):
        await resume(authorization=authorization, authorize=True)
    saved = json.loads(f.journal.read_text())["supervisor"]
    assert saved["merge_authorization"]["reviewer_id"] == f.packet["reviewer_id"]
    assert saved["merge_review_journal"] == (f.path.name if beside else f"../{REVIEWS}/review.json")
    # While the reviewer still holds the verification, a plain resume waits on the checks alone.
    with pytest.raises(iteration_publish.Hold, match="Required hosted checks"):
        await resume()
    caps = (await f.api.get("/api/agent/capabilities", headers=f.reviewer)).json()
    released = await f.api.patch(f"/api/agent/assignments/{f.packet['verdict']['assignment_id']}",
        headers=command_headers(f.pm["X-Agent-API-Key"], "release-while-checks-run"),
        json={"state": "cancelled", "expected_queue_revision": caps["actor"]["queue_revision"]})
    assert released.status_code == 200, released.text
    provider.checks_ready = True
    with pytest.raises(iteration_publish.Hold, match="does not confirm the journal's reviewer"):
        await resume()
    # An authorization saved without its reviewer journal cannot be resumed unchecked.
    stored = json.loads(f.journal.read_text())
    del stored["supervisor"]["merge_review_journal"]
    f.journal.write_text(json.dumps(stored))
    with pytest.raises(iteration_publish.Hold, match="Supply the merge authorization again"):
        await resume()
    assert not merges


async def test_rejection_records_no_pre_merge_approval(delivery, tmp_path, monkeypatch):
    f = delivery
    f.packet["verdict"].update(verdict="reject", reason="Missing artifact", rework_actor_id=f.actor)
    f.packet["verdict"]["evidence"]["criteria"][0].update(result="fail", note="Artifact missing")
    f.assessment.write_text(json.dumps(f.packet))
    assert await f.run(assess=True) == 2 and await f.status() == 0
    assert f.record()["outcome"] == "rework_requested" and "pre_merge_approval" not in f.record()
    with pytest.raises(iteration_publish.Hold, match="lacks a passing pre-merge assessment"):
        await _guard(f, monkeypatch, {"review_journal": f.path.name}, json.loads(f.journal.read_text()),
                     tmp_path / "authorization.json")


async def test_server_approval_before_merge_closes_once_after_merge(delivery, tmp_path, monkeypatch):
    f = delivery
    f.server_approval = True
    path = f"/api/tasks/{f.task['id']}"
    f.observed["draft"] = True
    assert await f.run(assess=True, require_guard=True) == 2
    assert f.record()["review_path"] == iteration_review.SERVER_APPROVAL and not f.posts
    f.observed["draft"] = False
    assert await f.run(authorize=False, require_guard=True) == 2 and not f.posts
    assert await f.run(require_guard=True) == 2 and len(f.posts) == 1
    record = f.record()
    approval = record["server_approval"]
    assert approval["state"] == "pending" and approval["commit_sha"] == HEAD and approval["pr_url"] == PR
    assert approval["assignment_id"] == f.packet["verdict"]["assignment_id"]
    task = (await f.api.get(path, headers=f.pm)).json()
    assert task["status"] == "resolved" and not task["is_accepted"]
    # The merge guard confirms the reviewer and WorkChord's approval from the coordinator's own reads.
    bound = await _guard(f, monkeypatch, {"review_journal": f.path.name}, json.loads(f.journal.read_text()),
                         tmp_path / "authorization.json")
    assert bound["reviewer_id"] == f.packet["reviewer_id"]
    # Closing before the merge is refused and the runner does not try.
    def early_close():
        with httpx.Client() as client:
            return client.post("http://test/api" + iteration_review.MERGE_CLOSE, headers=command_headers(
                f.reviewer_key, "early-close"), json={"assignment_id": approval["assignment_id"], "approval_id": approval["id"]})
    early = await asyncio.to_thread(early_close)
    assert early.status_code == 409 and early.json()["detail"]["code"] == "delivery_merge_pending"
    f.close_posts.clear()
    assert await f.run() == 2 and not f.close_posts
    await f.merge()
    f.lose_close = True
    assert await f.run() == 2 and f.record()["close_request_attempts"][-1]["status"] == "response_unknown"
    assert await f.restart() == 2
    assert len(f.close_posts) == 2 and f.close_posts[0] == f.close_posts[1] and len(f.posts) == 1
    assert await f.status() == 0
    result = f.record()
    assert result["outcome"] == "accepted" and result["verdict_receipt"]["merge_approval"]["state"] == "closed"
    assert result["verified_merge"]["merge_commit_sha"] == MERGE and not f.pm_posts
    assert await f.run() == 2 and await f.status() == 0 and len(f.close_posts) == 2
    timeline = (await f.api.get(path + "/timeline", headers=f.pm)).json()["items"]
    assert sum(item["title"] == "agent.verification_verdict" for item in timeline) == 1
    assert sum(item["item_type"] == "status_log" and item["payload"].get("to_status") == "closed" for item in timeline) == 1


async def test_server_approval_goes_stale_after_a_material_change(delivery):
    f = delivery
    f.server_approval = True
    assert await f.run(assess=True) == 2 and f.record()["server_approval"]["state"] == "pending"
    path = f"/api/tasks/{f.task['id']}"
    changed = await f.api.put(path, headers=f.pm, json={"title": "Revised result", "expected_version": f.task["version"]})
    assert changed.status_code == 200, changed.text
    await f.merge()
    assert await f.run() == 2 and not f.close_posts
    task = (await f.api.get(path, headers=f.pm)).json()
    assert task["status"] == "resolved" and not task["is_accepted"]


async def test_server_path_after_merge_closes_with_the_verdict(delivery):
    f = delivery
    f.server_approval = True
    await f.merge()
    assert await f.run(assess=True) == 2 and "server_approval" not in f.record() and not f.posts
    assert await f.renew() == 0
    assert await f.run() == 2 and await f.status() == 0
    result = f.record()
    assert result["outcome"] == "accepted" and result["review_path"] == iteration_review.SERVER_APPROVAL
    assert len(f.posts) == 1 and not f.close_posts
    timeline = (await f.api.get(f"/api/tasks/{f.task['id']}/timeline", headers=f.pm)).json()["items"]
    assert sum(item["item_type"] == "status_log" and item["payload"].get("to_status") == "closed" for item in timeline) == 1


async def test_merge_guard_requires_workchord_record_of_the_server_approval(delivery, tmp_path, monkeypatch):
    f = delivery
    f.server_approval = True
    assert await f.run(assess=True) == 2 and f.record()["server_approval"]
    submission = json.loads(f.journal.read_text())
    forged = f.record()
    forged["server_approval"] = {**forged["server_approval"], "id": 9999}
    forged_path = tmp_path / "forged-review.json"
    forged_path.write_text(json.dumps(forged))
    with pytest.raises(iteration_publish.Hold, match="does not confirm the journal's non-closing approval"):
        await _guard(f, monkeypatch, {"review_journal": str(forged_path)}, submission, tmp_path / "authorization.json")
    missing = {key: value for key, value in f.record().items() if key != "server_approval"}
    forged_path.write_text(json.dumps(missing))
    with pytest.raises(iteration_publish.Hold, match="does not confirm the journal's non-closing approval"):
        await _guard(f, monkeypatch, {"review_journal": str(forged_path)}, submission, tmp_path / "authorization.json")


def supervised(f, *, merge_head=MERGE):
    """Give the fixture's publication journal the supervisor state a delivered candidate has."""
    record = json.loads(f.journal.read_text())
    operations = {} if merge_head is None else {"merge": {
        "intent": {"pr_number": 7, "head": HEAD, "base_head": record["base_head"]}, "key": "merge", "attempts": [],
        "receipt": {"operation": "merge", "key": "merge", "observed_at": "2026-01-20T10:10:00+00:00", "pr_number": 7,
                    "head": HEAD, "merge_head": merge_head, "target_head": merge_head}}}
    record["supervisor"] = {
        "schema_version": 1, "operations": operations, "last_receipt": None, "blocked": None, "required_ci_checks": ["Backend"],
        "publication_authorized": True, "lease_seconds": 3600, "next_owner": {"role": "reviewer", "actor_id": None},
        "fence": {"generation": 1, "task_version": 1, "state": "released", "expires_at": None}}
    f.journal.write_text(json.dumps(record))


async def accept(f):
    """Assess, merge and accept the submitted candidate, which closes its task."""
    assert await f.run(assess=True) == 2
    await f.merge()
    assert await f.run() == 2 and await f.renew() == 0
    assert await f.run() == 2 and await f.status() == 0
    assert f.record()["outcome"] == "accepted"


async def test_accepted_delivery_stays_discoverable_for_its_deployment(delivery, capsys):
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f)
    await accept(f)
    assert await f.readback() == 0
    record = json.loads(f.journal.read_text())
    receipt = record["supervisor"]["operations"]["acceptance"]["receipt"]
    assert receipt["merge_head"] == MERGE and receipt["head"] == HEAD and receipt["accepted_at"]
    capsys.readouterr()
    status = Namespace(journal=f.journal, live=False)
    assert iteration_supervisor.status(status) == 0
    shown = json.loads(capsys.readouterr().out)
    assert (shown["stage"], shown["next_action"], shown["next_owner"]["role"]) == ("accepted", "deliver_release", "coordinator")
    provider = SimpleNamespace(
        pull_request_for_merge=lambda repository, number: {**record["pr"], "state": "MERGED", "isDraft": False,
                                                           "mergeCommit": {"oid": MERGE}, "mergedAt": "2026-01-20T10:10:00Z"},
        merge_parents=lambda repository, commit: [record["base_head"], HEAD],
        current_base=lambda repository, base: MERGE, target_contains=lambda repository, commit, target: True)
    # A resumed supervisor only reads: no worker client exists to publish or submit with.
    resume = Namespace(command="resume", journal=f.journal, repository_root=f.journal.parent / "checkout", submission=None,
                       merge_authorization=None, authorize_merge=False, authorize_publication=True)
    before = (await f.api.get(f"/api/tasks/{f.task['id']}", headers=f.pm)).json()["version"]
    assert iteration_supervisor.execute(resume, provider=provider) == 0
    assert json.loads(capsys.readouterr().out)["next_action"] == "deliver_release"
    assert (await f.api.get(f"/api/tasks/{f.task['id']}", headers=f.pm)).json()["version"] == before


async def test_lost_merge_and_acceptance_are_both_recovered_after_the_task_closed(delivery, capsys):
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f, merge_head=None)
    await accept(f)
    # An earlier readback of the closed task had left the journal stale.
    record = json.loads(f.journal.read_text())
    record["stage"] = iteration_publish.STALE
    f.journal.write_text(json.dumps(record))
    assert await f.readback() == 0
    capsys.readouterr()
    assert iteration_supervisor.status(Namespace(journal=f.journal, live=False)) == 0
    assert json.loads(capsys.readouterr().out)["next_action"] == "confirm_merge"


async def test_coordinator_pass_recovers_a_lost_merge_and_then_the_acceptance(delivery, monkeypatch):
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f, merge_head=None)
    record = json.loads(f.journal.read_text())
    # The authorized merge was issued and its reply lost with the process.
    record["supervisor"]["operations"]["merge"] = {
        "intent": {"pr_number": 7, "head": HEAD, "base_head": record["base_head"]}, "key": "merge", "receipt": None,
        "attempts": [{"number": 1, "outcome": "in_flight", "started_at": "2026-01-20T10:09:00+00:00"}]}
    f.journal.write_text(json.dumps(record))
    provider = SimpleNamespace(
        pull_request_for_merge=lambda repository, number: {**record["pr"], "state": "MERGED", "isDraft": False,
                                                           "mergeCommit": {"oid": MERGE}, "mergedAt": "2026-01-20T10:10:00Z"},
        merge_parents=lambda repository, commit: [record["base_head"], HEAD],
        current_base=lambda repository, base: MERGE, target_contains=lambda repository, commit, target: True)

    async def coordinate():
        def advance():
            return iteration_supervisor.coordinate_delivery(
                f.journal, f.journal.parent, provider=provider, claim=lambda record: None, confirm_merge=pytest.fail,
                coordinator=iteration_publish.CoordinatorReadbackClient("http://test/api", f.coordinator_key))
        with monkeypatch.context() as patch:
            patch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
            get_settings.cache_clear()
            try:
                return await asyncio.to_thread(advance)
            finally:
                get_settings.cache_clear()

    assert await f.run(assess=True) == 2
    await f.merge()
    waiting = await coordinate()
    assert (waiting["stage"], waiting["next_action"], waiting["next_owner"]["role"]) == ("merged", "review", "reviewer")
    assert await f.run() == 2 and await f.renew() == 0 and await f.run() == 2 and await f.status() == 0
    accepted = await coordinate()
    assert (accepted["stage"], accepted["next_action"]) == ("accepted", "deliver_release")
    assert await coordinate() == accepted


ALL_STAGES = ["plan", "merge", "deploy"]


def coordinator_pass(f, monkeypatch, provider, confirm=pytest.fail, *, authorized=ALL_STAGES, requested=ALL_STAGES, host=ALL_STAGES):
    """The step of a `deliver` pass for this delivery, in its own process and with its own credential."""
    from app.cli import iteration_delivery, iteration_release
    from app.cli.iteration_coordinator import Scope

    record = json.loads(f.journal.read_text())
    setup = iteration_delivery.Setup(Namespace(repository_root=f.journal.parent / "checkout"))
    setup.instance = {"authorized_stages": authorized, "requested_stages": requested}
    setup.host, setup.runtimes, setup.origin, setup.repository = {"authorized_stages": host}, {}, "http://test", REPO
    setup.directory, setup.scope = f.journal.parent, Scope(record["project_id"], record["iteration_id"], 15, "1" * 32)
    # The disposable server has no loopback address.
    monkeypatch.setattr(iteration_delivery, "_service_origin", lambda value: True)

    def advance():
        workchord = iteration_release.ReleaseWorkChord("http://test", f.coordinator_key)
        workchord.client = httpx.Client(base_url="http://test/api/", headers={"X-Admin-API-Key": f.coordinator_key})
        coordinator = iteration_publish.CoordinatorReadbackClient("http://test/api", f.coordinator_key)
        with naming_files_beside(setup.directory):
            return iteration_delivery._delivery(setup, f.journal, setup.release_host(1, confirm), (provider, provider, coordinator, workchord))

    async def run():
        with monkeypatch.context() as patch:
            patch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
            get_settings.cache_clear()
            try:
                return await asyncio.to_thread(advance)
            finally:
                get_settings.cache_clear()
    return run


async def test_held_approval_is_read_after_the_pull_request_was_merged_by_hand(delivery, monkeypatch):
    f = delivery
    f.server_approval = True
    supervised(f, merge_head=None)
    pull = {**json.loads(f.journal.read_text())["pr"], "state": "OPEN", "isDraft": False}
    provider = SimpleNamespace(
        pull_request_for_merge=lambda repository, number: dict(pull),
        merge_parents=lambda repository, commit: [json.loads(f.journal.read_text())["base_head"], HEAD],
        current_base=lambda repository, base: MERGE, target_contains=lambda repository, commit, target: True)
    step = coordinator_pass(f, monkeypatch, provider)
    # The reviewer approved before the merge, and no coordinator was running.
    assert await f.run(assess=True) == 2 and f.record()["server_approval"]["state"] == "pending"
    held = await step()
    assert (held["next_action"], held["next_owner"]["role"]) == ("authorize_merge", "coordinator"), held
    await f.merge()
    pull.update(state="MERGED", mergeCommit={"oid": MERGE}, mergedAt="2026-01-20T10:10:00Z")
    merged = await step()
    assert (merged["stage"], merged["next_action"], merged["next_owner"]["role"]) == ("merged", "review", "reviewer")
    # The reviewer closes from the held approval; its verdict is posted once.
    assert await f.run() == 2 and await f.status() == 0 and len(f.posts) == 1 and len(f.close_posts) == 1
    accepted = await step()
    assert (accepted["stage"], accepted["next_action"]) == ("accepted", "deliver_release")


async def authorized_merge(f, **authorization):
    """Record a merge authorization, and return a provider that can merge exactly this candidate."""
    supervised(f, merge_head=None)
    assert await f.run(assess=True, require_guard=True) == 2
    record, merges = json.loads(f.journal.read_text()), []
    pull = {**record["pr"], "state": "OPEN", "isDraft": False}
    provider = SimpleNamespace(
        merges=merges, pull_request_for_merge=lambda repository, number: dict(pull),
        merge_exact=lambda *args: (merges.append(args), pull.update(
            state="MERGED", mergeCommit={"oid": MERGE}, mergedAt="2026-01-20T10:10:00Z")),
        required_checks_passed=lambda *args: True, merge_parents=lambda repository, commit: [record["base_head"], HEAD],
        current_base=lambda repository, base: MERGE if merges else record["base_head"],
        target_contains=lambda repository, commit, target: True)
    supplied = {key: record[key] for key in ("instance", "project_id", "iteration_id", "task_id", "assignment_id", "run_id",
                                             "repository", "base", "base_head", "head")}
    version = record["submission_readback"]["task"]["version"]
    record["supervisor"]["merge_authorization"] = {
        **supplied, "pr_number": 7, "task_version": version, "action": "github.pull_request.merge",
        "independent_review_sha256": "0" * 64, **authorization}
    f.journal.write_text(json.dumps(record))
    return provider


async def test_interrupted_merge_is_read_back_and_kept_as_interrupted(delivery, monkeypatch):
    f = delivery
    provider = await authorized_merge(f)
    real = provider.merge_exact

    class Killed(BaseException):
        """The coordinator process ends after the merge and before its result is saved."""

    def dies(*args):
        real(*args)
        raise Killed

    provider.merge_exact = dies
    with pytest.raises(Killed):
        await coordinator_pass(f, monkeypatch, provider, lambda: None)()
    provider.merge_exact = pytest.fail
    done = await coordinator_pass(f, monkeypatch, provider)()
    merge = json.loads(f.journal.read_text())["supervisor"]["operations"]["merge"]
    assert done["stage"] == "merged" and [row["outcome"] for row in merge["attempts"]] == ["interrupted"], merge


def live_action(f, provider):
    """What `status --live` names as the next action, read without a write."""
    from app.cli import iteration_supervisor

    before = f.journal.read_bytes()
    journal = iteration_supervisor.Journal(f.journal, json.loads(before))
    step = iteration_supervisor._live_step(journal, provider, f.journal.parent, None).step
    assert f.journal.read_bytes() == before
    return step.action


async def test_merge_that_changed_at_the_provider_before_the_acceptance_is_reconciled(delivery, monkeypatch):
    f = delivery
    provider = await authorized_merge(f)
    assert (await coordinator_pass(f, monkeypatch, provider, lambda: None)())["stage"] == "merged"
    assert live_action(f, provider) == "review"
    real = provider.pull_request_for_merge
    provider.pull_request_for_merge = lambda *args: {**real(*args), "mergeCommit": {"oid": "e" * 40}}
    held = await coordinator_pass(f, monkeypatch, provider)()
    assert held["next_action"] == "reconcile" and "differs from the journaled receipt" in held["blocker"], held


async def test_state_that_a_step_changed_is_saved_when_the_pass_ends(delivery, monkeypatch):
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f, merge_head=None)
    monkeypatch.setattr(iteration_supervisor, "_merge", lambda provider, journal, *args, **kwargs: journal.state.update(blocked="changed"))
    monkeypatch.setattr(iteration_publish, "_coordinator_readback", lambda *args, **kwargs: 0)
    await coordinator_pass(f, monkeypatch, None)()
    assert json.loads(f.journal.read_text())["supervisor"]["blocked"] == "changed"


async def test_pass_reads_a_submission_that_no_coordinator_confirmed_yet(delivery, monkeypatch):
    f = delivery
    supervised(f, merge_head=None)
    record = json.loads(f.journal.read_text())
    del record["coordinator_readback"]
    f.journal.write_text(json.dumps({**record, "stage": iteration_publish.PENDING}))
    pull = {**record["pr"], "state": "OPEN", "isDraft": False}
    provider = SimpleNamespace(pull_request_for_merge=lambda repository, number: dict(pull))
    held = await coordinator_pass(f, monkeypatch, provider)()
    stored = json.loads(f.journal.read_text())
    assert (held["next_action"], held["next_owner"]["role"]) == ("authorize_merge", "coordinator"), held
    assert held["stage"] == iteration_publish.VERIFIED
    # The journal now also names the coordinator that continued it.
    assert stored["stage"] == iteration_publish.VERIFIED and stored["owner"] == {
        "actor_id": 15, "installation_id": "1" * 32, "generation": 1}


async def test_accepted_candidate_takes_no_merge_authorization_and_only_its_own_merge(delivery, monkeypatch):
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f, merge_head=None)
    await accept(f)
    assert await f.readback() == 0
    record = json.loads(f.journal.read_text())
    path = f.journal.parent / "authorization.json"
    path.write_text("{}")
    for authorization, authorize in ((path, True), (path, False), (None, True)):
        with pytest.raises(iteration_publish.Hold, match="already merged and accepted"):
            iteration_supervisor._merge(None, iteration_supervisor.Journal(f.journal, json.loads(json.dumps(record))), None, None,
                                        authorization=authorization, authorize=authorize)
    merged = {**record["pr"], "state": "MERGED", "isDraft": False, "mergeCommit": {"oid": "e" * 40}, "mergedAt": "2026-01-20T10:10:00Z"}
    provider = SimpleNamespace(
        pull_request_for_merge=lambda repository, number: dict(merged), merge_parents=lambda repository, commit: [record["base_head"], HEAD],
        current_base=lambda repository, base: MERGE, target_contains=lambda repository, commit, target: True)
    held = await coordinator_pass(f, monkeypatch, provider)()
    assert held["next_action"] == "reconcile" and "differs from the provider's merge" in held["blocker"], held
    merged["mergeCommit"] = {"oid": MERGE}
    done = await coordinator_pass(f, monkeypatch, provider)()
    assert (done["stage"], done["next_action"]) == ("accepted", "deliver_release")
    assert live_action(f, provider) == "deliver_release"
    assert json.loads(f.journal.read_text())["supervisor"]["next_owner"]["role"] == "coordinator"


async def test_replaced_coordinator_does_not_merge(delivery, monkeypatch):
    f = delivery
    provider = await authorized_merge(f)

    def replaced():
        raise iteration_publish.Hold("Another coordinator replaced this one")

    held = await coordinator_pass(f, monkeypatch, provider, replaced)()
    assert "replaced this one" in held["blocker"] and provider.merges == [], held
    done = await coordinator_pass(f, monkeypatch, provider, lambda: None)()
    assert len(provider.merges) == 1 and done["stage"] == "merged", done


@pytest.mark.parametrize("profile,owner", [("authorized", "instance profile owner"), ("requested", "instance profile owner"),
                                           ("host", "host owner")])
async def test_merge_stage_that_one_profile_leaves_out_names_who_can_add_it(delivery, monkeypatch, profile, owner):
    f = delivery
    provider = await authorized_merge(f)
    for _ in range(2):
        held = await coordinator_pass(f, monkeypatch, provider, **{profile: ["plan", "deploy"]})()
        assert (held["next_action"], held["next_owner"]["role"]) == ("authorize_merge", owner), held
        assert "merge stage is not authorized" in held["blocker"] and provider.merges == []
    # Somebody merges it by hand: that is only read, so it needs no stage.
    provider.merge_exact()
    done = await coordinator_pass(f, monkeypatch, provider, **{profile: ["plan", "deploy"]})()
    assert len(provider.merges) == 1 and done["stage"] == "merged", done


@pytest.mark.parametrize("state,directory", [
    *((state, directory) for state in ("missing", "not JSON", "not an object") for directory in (".", REVIEWS, f"../{REVIEWS}")),
    *((state, f"../{REVIEWS}") for state in STATES if state not in ("missing", "not JSON", "not an object"))])
async def test_unusable_reviewer_journal_holds_without_a_host_path_in_the_journal(delivery, monkeypatch, directory, state):
    f = delivery
    provider = await authorized_merge(f, reviewer_id=3)
    with unusable(f.journal.parent / directory / "left (there).json", state) as path:
        record = json.loads(f.journal.read_text())
        record["supervisor"]["merge_review_journal"] = f"{directory}/{path.name}"
        f.journal.write_text(json.dumps(record))
        held = await coordinator_pass(f, monkeypatch, provider)()
    blocker = saved(f"the reviewer journal of task {record['task_id']}" + (f" {path.name}" if directory == "." else ""), state)
    assert held["next_action"] == "reconcile" and held["blocker"] == blocker and provider.merges == []
    state = json.loads(f.journal.read_text())["supervisor"]
    assert state["blocked"] == state["recheck"]["blocker"] == blocker


@pytest.mark.parametrize("fails,blocker,action", [
    (lambda root: iteration_publish._git(root / CHECKOUT, "status"),
     "Git inspection failed (FileNotFoundError ENOENT); check the checkout on the host that ran the command", "reconcile"),
    (lambda root: iteration_publish._git(root, "rev-parse", "--resolve-git-dir", str(root)),
     "Git inspection failed (git rev-parse: exit code 128); check the checkout on the host that ran the command", "reconcile"),
    (lambda root: (root / "reviews/first.json").read_bytes(),
     "Read unavailable (FileNotFoundError ENOENT); retry reconciliation", "retry_readback"),
    (lambda root: (root / "first.json").read_bytes(), "Read unavailable (FileNotFoundError ENOENT for first.json); retry reconciliation",
     "retry_readback"),
    (lambda root: (root.parent / CHECKOUT).read_bytes(), "Read unavailable (FileNotFoundError ENOENT); retry reconciliation",
     "retry_readback"),
    (timed_out, "Read unavailable (gh pr: no result after 60 seconds); retry reconciliation", "retry_readback"),
    (lambda root: httpx.Response(502, request=httpx.Request("GET", "http://test/api/tasks/7?x=1"), text=str(root)).raise_for_status(),
     "Read unavailable (HTTP 502 at /api/tasks/7); retry reconciliation", "retry_readback"),
])
async def test_text_from_outside_is_replaced_in_the_task_journal(delivery, monkeypatch, capsys, fails, blocker, action):
    from app.cli import iteration_supervisor

    f = delivery
    provider = await authorized_merge(f)
    provider.pull_request_for_merge = lambda repository, number: fails(f.journal.parent)
    held = await coordinator_pass(f, monkeypatch, provider)()
    assert (held["blocker"], held["next_action"]) == (blocker, action)
    resume = Namespace(command="resume", journal=f.journal, repository_root=f.journal.parent, submission=None,
                       merge_authorization=None, authorize_merge=False, authorize_publication=False)
    for step in (None, lambda: iteration_supervisor.execute(resume, provider=provider)):
        if step:
            with pytest.raises((iteration_publish.Hold, OSError, subprocess.SubprocessError, httpx.HTTPError)):
                step()
        state = json.loads(f.journal.read_text())["supervisor"]
        assert state["blocked"] == blocker and state["recheck"]["action"] == action
    capsys.readouterr()
    assert iteration_supervisor.status(Namespace(journal=f.journal, live=False)) == 0
    assert not names_host(capsys.readouterr().out)


async def test_way_out_of_a_pull_request_that_was_not_observed_works_on_the_server(delivery, monkeypatch):
    """Follow the text of the hold with the server's own routes, and read the task as the release does."""
    from app.cli import iteration_release
    from app.services.system_settings_service import RuntimeSettingsService

    f = delivery
    supervised(f)
    await accept(f)
    admin, address = {"X-Admin-API-Key": f.coordinator_key}, f"/api/tasks/{f.task['id']}"
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
    get_settings.cache_clear()
    elsewhere, down = "https://github.com/acme/other/pull/3", []

    def github(request):
        if down:
            return httpx.Response(503, json={})
        if request.url.path.endswith("/check-runs"):
            return httpx.Response(200, json={"total_count": 0, "check_runs": []})
        if request.url.path == "/repos/acme/other/pulls/3":
            repo = {"full_name": "acme/other"}
            return httpx.Response(200, json={**f.observed, "number": 3, "html_url": elsewhere, "merge_commit_sha": "e" * 40,
                                             "head": {"repo": repo, "ref": "topic", "sha": "9" * 40},
                                             "base": {"repo": repo, "ref": "trunk"}})
        return httpx.Response(200, json=f.observed)

    async def disposable(cls, db):
        settings = await RuntimeSettingsService(db).get_github_settings()
        return cls(db, settings_override=settings, transport=httpx.MockTransport(github))

    monkeypatch.setattr(GitHubStatusService, "from_runtime", classmethod(disposable))

    async def read():
        response = await f.api.get(address, headers=admin)
        assert response.status_code == 200, response.text
        return response.json()

    async def call(method, path, body=None, **headers):
        response = await f.api.request(method, path, headers={**admin, **headers}, json=body)
        assert response.status_code < 300, response.text
        return response.json()

    def pulls(task):
        return [row["url"] for row in iteration_release._merged_pulls({"repository": REPO, "target": "trunk"}, task)]

    task = await read()
    assert task["is_accepted"] and pulls(task) == [PR]
    own, = (link["id"] for link in task["external_links"] if link["url"] == PR)
    # A failed read: refreshing the link is enough, and the acceptance stays.
    down.append(True)
    await call("POST", f"/api/external-links/{own}/refresh-github")
    with pytest.raises(iteration_publish.Hold, match=f"{PR}. Refresh this link in WorkChord"):
        pulls(await read())
    down.clear()
    await call("POST", f"/api/external-links/{own}/refresh-github")
    task = await read()
    assert task["is_accepted"] and pulls(task) == [PR]

    async def accept_again():
        task = await read()
        await call("POST", f"{address}/acceptance", {
            "expected_version": task["version"], "brief_revision": task["brief_revision"], "verdict": "accept",
            "artifact_revision": task["artifact_revision"], "reason": "Accepted before", "evidence": "The review of this merge"},
            **{"X-Review-Override": "true", "X-Command-Reason": "Accepted before"})
        return await read()

    # A pull request of another repository: its link goes, which also ends the acceptance, and the acceptance is recorded again.
    link = await call("POST", f"{address}/external-links/github", {"url": elsewhere})
    await call("POST", f"/api/external-links/{link['id']}/refresh-github")
    task = await accept_again()
    assert task["is_accepted"]
    with pytest.raises(iteration_publish.Hold, match=f"{elsewhere}. Remove this link from the task and record"):
        pulls(task)
    await call("DELETE", f"/api/external-links/{link['id']}")
    task = await read()
    assert task["status"] == "closed" and not task["is_accepted"] and pulls(task) == [PR]
    task = await accept_again()
    assert task["is_accepted"] and pulls(task) == [PR]


async def test_shipped_release_can_be_opened_again_on_the_server_for_another_cut(delivery, monkeypatch):
    f = delivery
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
    get_settings.cache_clear()
    headers = {"X-Admin-API-Key": f.coordinator_key, "X-Command-Reason": "Cut the release again"}
    created = await f.api.post(f"/api/projects/{f.task['project_id']}/releases", headers=headers, json={
        "name": "1.2.0", "version": "1.2.0", "status": "building", "task_ids": [f.task["id"]]})
    assert created.status_code == 201, created.text
    for body, status in (({"status": "shipped", "shipped_at": "2026-01-20T10:00:00+00:00"}, "shipped"),
                         ({"status": "building", "version": "1.2.1"}, "building"),
                         ({"status": "shipped", "shipped_at": "2026-01-21T10:00:00+00:00"}, "shipped")):
        changed = await f.api.put(f"/api/releases/{created.json()['id']}", headers=headers, json=body)
        assert changed.status_code == 200 and changed.json()["status"] == status, changed.text
    assert changed.json()["version"] == "1.2.1" and changed.json()["shipped_at"].startswith("2026-01-21")


async def test_acceptance_counts_only_for_the_submitted_candidate_and_its_merge(delivery, monkeypatch):
    """Change one fact of the accepted task at a time; each of them alone keeps the acceptance out of the journal."""
    from app.cli import iteration_supervisor

    f = delivery
    supervised(f)
    await accept(f)
    monkeypatch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
    get_settings.cache_clear()
    record = json.loads(f.journal.read_text())
    task = (await f.api.get(f"/api/tasks/{f.task['id']}", headers={"X-Admin-API-Key": f.coordinator_key})).json()
    assert iteration_publish._accepted_observation(record, task)["merge_head"] == MERGE
    for change in ({"is_accepted": False}, {"accepted_at": None}, {"status": "resolved"}, {"displayed_state": "canceled"},
                   {"title": "Another result"}, {"artifact_revision": 99}):
        with pytest.raises(iteration_publish.Hold, match="not an acceptance of the submitted candidate"):
            iteration_publish._accepted_observation(record, {**task, **change})
    links = task["external_links"]
    own, = (link for link in links if link["url"] == PR)
    rest = [link for link in links if link["url"] != PR]
    for facts in ({"merged": False}, {"head_sha": "9" * 40}, {"base_ref": "other"}, {"repo_full_name": "acme/other"},
                  {"repo_full_name": None}, {"merge_commit_sha": None}, {"merge_commit_sha": "main"}):
        changed = {**own, "metadata_json": {**own["metadata_json"], **facts}}
        with pytest.raises(iteration_publish.Hold):
            iteration_publish._accepted_observation(record, {**task, "external_links": [*rest, changed]})
    for changed in ([*links, own], [*rest, {**own, "metadata_json": None}], rest):
        with pytest.raises(iteration_publish.Hold):
            iteration_publish._accepted_observation(record, {**task, "external_links": changed})
    # A merge that the journal recorded has to be the accepted one, and recording twice changes nothing.
    observation = iteration_publish._accepted_observation(record, task)
    with pytest.raises(iteration_publish.Hold, match="accepted merge differs"):
        iteration_supervisor.record_acceptance(json.loads(f.journal.read_text()), {**observation, "merge_head": "e" * 40})
    iteration_supervisor.record_acceptance(record, observation)
    stored = json.dumps(record, sort_keys=True)
    iteration_supervisor.record_acceptance(record, observation)
    assert json.dumps(record, sort_keys=True) == stored


async def test_acceptance_is_recorded_only_in_a_supervised_journal_that_may_be_written(delivery, monkeypatch):
    f = delivery
    await accept(f)
    assert await f.readback() == 2 and json.loads(f.journal.read_text())["stage"] == iteration_publish.STALE
    supervised(f)
    before = f.journal.read_bytes()

    def only_read():
        with ExitStack() as resources:
            client = iteration_publish.CoordinatorReadbackClient("http://test/api", f.coordinator_key)
            return iteration_publish._coordinator_readback(f.journal, client, resources, read_only=True)

    with monkeypatch.context() as patch:
        patch.setenv("WORKCHORD_ADMIN_API_KEY", f.coordinator_key)
        get_settings.cache_clear()
        assert await asyncio.to_thread(only_read) == 0
    get_settings.cache_clear()
    assert f.journal.read_bytes() == before
    assert await f.readback() == 0 and "acceptance" in json.loads(f.journal.read_text())["supervisor"]["operations"]


async def test_acceptance_of_another_merge_is_refused(delivery, capsys):
    f = delivery
    supervised(f, merge_head="e" * 40)
    await accept(f)
    assert await f.readback() == 2
    assert "accepted merge differs" in capsys.readouterr().err
    assert "acceptance" not in json.loads(f.journal.read_text())["supervisor"]["operations"]
