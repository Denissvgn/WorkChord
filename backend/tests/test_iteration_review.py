"""Exercise reviewer reconciliation through the CLI and a disposable WorkChord app."""

import asyncio
from datetime import timedelta
from functools import partial
import hmac
from importlib.metadata import entry_points
import json
import multiprocessing
from types import SimpleNamespace

import httpx
import pytest
from sqlalchemy import select

from app.cli import iteration_publish, iteration_review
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


class MergeApprovalServer:
    """Fake of WorkChord's non-closing approval contract layered over the real in-process server.

    Request and response shapes follow AgentMergeApprovalReceipt, AgentMergeClose and
    AgentMergeCloseResponse. A pass before WorkChord verifies the merge is kept as a
    pending approval; merge-close is refused with delivery_merge_pending until then and
    afterwards closes the task through the real verdict, once per idempotency key.
    """

    def __init__(self, fixture, api, task_id, pm, pm_key, reviewer_key):
        self.f, self.api, self.task_id, self.pm, self.pm_key = fixture, api, task_id, pm, pm_key
        self.reviewer = {"X-Agent-API-Key": reviewer_key}

    async def _json(self, method, path, headers, **kwargs):
        response = await self.api.request(method, "/api" + path, headers=headers, **kwargs)
        assert response.status_code in (200, 201), response.text
        return response.json()

    async def _task(self):
        return await self._json("GET", f"/tasks/{self.task_id}", self.pm)

    async def merge_hold(self):
        view = await self._json("GET", f"/tasks/{self.task_id}/github-reconciliation", self.pm)
        pull, = [row for row in view["pull_requests"] if row["url"] == PR]
        if pull["merged"] and pull["merge_commit_sha"] and pull["target_branch"] == "trunk" and pull["observed_head_sha"] == HEAD:
            return None
        return {"reason": pull["state"] if pull["state"] in {"draft", "open", "closed_unmerged"} else "unconfirmed",
                "pull_request": PR}

    @staticmethod
    def _context(task):
        return {key: task[key] for key in ("title", "description", "brief", "brief_revision", "artifact_revision", "status")}

    async def receipt(self, approval):
        task = await self._task()
        reasons = []
        if approval["state"] == "pending":
            if task["status"] != "resolved":
                reasons.append("task_not_implemented")
            if (task["brief_revision"], task["artifact_revision"]) != (approval["brief_revision"], approval["artifact_revision"]):
                reasons.append("evidence_changed")
            elif self._context(task) != approval["context"]:
                reasons.append("task_context_changed")
        hold = await self.merge_hold() if approval["state"] == "pending" and not reasons else None
        receipt = {key: value for key, value in approval.items() if key not in {"context", "body", "event"}}
        receipt.update(state="stale" if reasons else approval["state"], stale_reasons=reasons, merge_hold=hold,
                       close_ready=approval["state"] == "pending" and not reasons and hold is None)
        return receipt

    @staticmethod
    def _reply(status, body):
        return httpx.Response(status, json=body)

    async def handle(self, request):
        route = request.url.path.removeprefix("/api")
        if route == "/agent/capabilities":
            response = await self.api.get(str(request.url), headers=request.headers)
            caps = response.json()
            caps["features"] = [*caps["features"], "merge-approval-receipt-v1"]
            return self._reply(response.status_code, caps)
        if route == f"/tasks/{self.task_id}/timeline" and "X-Admin-API-Key" in request.headers:
            response = await self.api.get(str(request.url), headers=request.headers)
            timeline = response.json()
            timeline["items"] += [approval["event"] for approval in self.f.approvals.values()]
            return self._reply(response.status_code, timeline)
        key = request.headers.get("Idempotency-Key")
        if route == iteration_review.VERDICT:
            body = json.loads(request.read())
            if key in self.f.server_replies:
                self.f.posts.append((route, key, request.read()))
                return self._reply(200, self.f.server_replies[key])
            if body["verdict"] != "pass" or await self.merge_hold() is None:
                return None
            self.f.posts.append((route, key, request.read()))
            hold = await self.merge_hold()
            context = await self._json("GET", f"/agent/tasks/{self.task_id}/context", self.reviewer,
                                       params={"assignment_id": body["assignment_id"]})
            assignment, task = context["assignment"], await self._task()
            if assignment["task_version"] != body["expected_task_version"] or assignment["state"] not in {"queued", "accepted"}:
                return self._reply(409, {"detail": {"code": "stale_verification"}})
            approval_id = 700 + len(self.f.approvals)
            approval = {
                "id": approval_id, "task_id": self.task_id, "assignment_id": assignment["id"],
                "actor_id": assignment["actor_id"], "state": "pending", "reviewed_task_version": body["expected_task_version"],
                "brief_revision": task["brief_revision"], "artifact_revision": task["artifact_revision"],
                "run_id": body["evidence"]["reviewed_delivery"]["run_id"], "candidate_digest": body.get("reviewed_candidate_digest"),
                "commit_sha": HEAD, "pr_url": PR, "hold_reason": hold["reason"], "closed_task_version": None,
                "created_at": "2026-01-20T10:00:00Z", "closed_at": None, "context": self._context(task), "body": body,
            }
            approval["event"] = {"item_type": "task_event", "timestamp": "2026-01-20T10:00:00Z",
                                 "title": "agent.verification_approval", "actor_type": "agent",
                                 "actor_id": assignment["actor_id"], "payload": {
                                     "approval_id": approval_id, "assignment_id": assignment["id"], "verdict": "pass",
                                     "reviewed_task_version": body["expected_task_version"], "commit_sha": HEAD,
                                     "pr_url": PR, "merge_hold": hold}}
            self.f.approvals[approval_id] = approval
            reply = {"review_assignment": assignment, "task": task, "merge_approval": await self.receipt(approval)}
            self.f.server_replies[key] = reply
            return self._reply(200, reply)
        if route.startswith("/agent/me/reviews/") and route.endswith("/merge-approval"):
            assignment_id = int(route.split("/")[4])
            mine = [a for a in self.f.approvals.values() if a["assignment_id"] == assignment_id
                    and request.headers["X-Agent-API-Key"] == self.reviewer["X-Agent-API-Key"]]
            if not mine:
                return self._reply(404, {"detail": "Merge approval not found"})
            return self._reply(200, await self.receipt(mine[-1]))
        if route == iteration_review.MERGE_CLOSE:
            self.f.close_posts.append((key, request.read()))
            if key in self.f.server_replies:
                reply = self.f.server_replies[key]
            else:
                data = json.loads(request.read())
                assert set(data) == {"assignment_id", "approval_id"}
                approval = self.f.approvals.get(data["approval_id"])
                if approval is None or approval["assignment_id"] != data["assignment_id"]:
                    return self._reply(409, {"detail": {"code": "merge_approval_not_found"}})
                if approval["state"] == "closed":
                    return self._reply(409, {"detail": {"code": "merge_approval_closed"}})
                current = await self.receipt(approval)
                if current["state"] == "stale":
                    return self._reply(409, {"detail": {"code": "merge_approval_stale"}})
                if not current["close_ready"]:
                    return self._reply(409, {"detail": {"code": "delivery_merge_pending"}})
                reply = await self._close(approval)
                self.f.server_replies[key] = reply
            if self.f.lose_close:
                self.f.lose_close = False
                raise httpx.ReadTimeout("Lost close reply after commit", request=request)
            return self._reply(200, reply)
        return None

    async def _close(self, approval):
        # Close through the real verdict on a current fence for the same reviewer.
        caps = await self._json("GET", "/agent/capabilities", self.reviewer)
        task = await self._task()
        headers = {"X-Agent-API-Key": self.pm_key, "X-Agent-Rationale": "Fake merge close",
                   "X-Correlation-ID": f"close-{approval['id']}"}
        await self._json("PATCH", f"/agent/assignments/{approval['assignment_id']}",
                         {**headers, "Idempotency-Key": f"close-cancel-{approval['id']}"},
                         json={"state": "cancelled", "expected_queue_revision": caps["actor"]["queue_revision"]})
        renewed = await self._json("POST", "/agent/assignments", {**headers, "Idempotency-Key": f"close-assign-{approval['id']}"},
                                   json={"actor_id": approval["actor_id"], "task_id": self.task_id, "purpose": "verification",
                                         "expected_task_version": task["version"]})
        body = {**approval["body"], "assignment_id": renewed["id"], "expected_task_version": renewed["task_version"]}
        verdict = await self._json("POST", "/agent/me/reviews/verdict", {
            **self.reviewer, "Idempotency-Key": f"close-verdict-{approval['id']}",
            "X-Agent-Rationale": "Fake merge close", "X-Correlation-ID": f"close-{approval['id']}"}, json=body)
        closed_task = verdict["task"]
        approval.update(state="closed", closed_task_version=closed_task["version"], closed_at="2026-01-20T11:00:00Z")
        assignment = {**verdict["review_assignment"], "id": approval["assignment_id"]}
        return {"review_assignment": assignment, "task": closed_task, "merge_approval": await self.receipt(approval)}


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
                                            "lease_seconds": 60, "model": worker_spec.default_model_binding_key})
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
                "observed_model": worker_spec.default_model_binding_key})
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
                                            "observed_model": reviewer_spec.default_model_binding_key,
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
                                  server_approval=False, approvals={}, server_replies={}, close_posts=[], lose_close=False,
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

        fake_server = MergeApprovalServer(fixture, api, task_id, pm, pm_key, reviewer_key)

        async def dispatch(request):
            assert request.url.host == "test"
            if fixture.server_approval:
                faked = await fake_server.handle(request)
                if faked is not None:
                    return faked
            if "X-Admin-API-Key" in request.headers:
                assert request.headers["X-Admin-API-Key"] == coordinator_key and "X-Agent-API-Key" not in request.headers
                assert request.method == "GET" and request.url.path in {
                    f"/api/tasks/{task_id}", f"/api/tasks/{task_id}/timeline", "/api/agent/assignments/page"}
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
                else:
                    assert route.startswith("/agent/assignments") and request.headers["X-Agent-API-Key"] == pm_key
                    fixture.pm_posts.append(request_record)
            response = await api.request(request.method, str(request.url), headers=request.headers, content=request.read())
            if request.method == fixture.lose_pm_method:
                fixture.lose_pm_method = None
                assert response.status_code in (200, 201), response.text
                raise httpx.ReadTimeout("Lost PM reply after commit", request=request)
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
