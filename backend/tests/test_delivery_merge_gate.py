"""Work delivered through a pull request stays Implemented until WorkChord verifies the merge."""

import json
import secrets
from contextlib import asynccontextmanager, nullcontext

import httpx
import pytest
from sqlalchemy import func, select

from app import database, mcp_server
from app.agent_contract import MERGE_APPROVAL_RECEIPT_FEATURE, agent_contract_features
from app.main import app
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.external_link import ExternalLink
from app.models.project import Project
from app.models.release import Release
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.services.agent_service import hash_api_key
from app.services.delivery_merge_gate import merge_hold
from tests.test_github_reconciliation import (  # noqa: F401
    MERGE, PR_URL, REPO, SHA_A, SHA_B, FakeGitHub, _as, _deliver_webhook, _delivery, _delivery_payload, _merge_rule,
    _project, github,
)
from tests.test_review_provenance_transports import databases
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401
from tests.test_delivery_scenarios import delivery_store  # noqa: F401
from tests.test_managed_authority import managed_store  # noqa: F401
from app.utils.time import utc_now

NOW = "2026-07-01T12:00:00Z"


def _merged(head=SHA_A, base="main"):
    payload = FakeGitHub.payload(head, NOW, state="closed", merged_at=NOW)
    payload["base"] = {"ref": base}
    return payload


def _observe(link, status, *, head=SHA_A, base="main", proof=True):
    """Record what the provider showed for a link, as a refresh would."""
    link.status = status
    link.metadata_json = {**(link.metadata_json or {}), "head_sha": head, "base_ref": base}
    link.github_merge_observation = ({"external_key": "example/project#39", "base_ref": base, "merge_commit_sha": MERGE}
                                     if status == "merged" and proof else None)


@pytest.mark.parametrize(("status", "head", "base", "proof", "rule", "expected"), [
    (None, SHA_A, "main", False, True, "unconfirmed"),
    ("open", SHA_A, "main", False, True, "open"),
    ("draft", SHA_A, "main", False, True, "draft"),
    ("closed", SHA_A, "main", False, True, "closed_unmerged"),
    ("merged", SHA_A, "main", False, True, "unconfirmed"),
    ("merged", SHA_A, "release", True, True, "wrong_target"),
    ("merged", SHA_B, "main", True, True, "stale_head"),
    ("merged", SHA_A, "main", True, True, None),
    ("merged", SHA_A, "release", True, False, None),
], ids=["unobserved", "open", "draft", "closed-unmerged", "merged-unconfirmed", "wrong-target", "stale-head",
        "verified", "no-project-target"])
async def test_the_hold_names_each_unverified_delivery_state(db_session, task_factory, actor_factory,
                                                           status, head, base, proof, rule, expected):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    if rule:
        await _merge_rule(db_session, project.id)
    if status is not None:
        _observe(link, status, head=head, base=base, proof=proof)
    await db_session.flush()
    hold = await merge_hold(db_session, task)
    assert (hold or {}).get("reason") == expected
    if hold is not None:
        assert hold["code"] == "delivery_merge_pending" and hold["external_key"] == "example/project#39"
        assert hold["submitted_sha"] == SHA_A and "stays Implemented" in hold["message"]
        assert hold["next_step"]["commands"]["mcp"] == "agent_run_github_catch_up"


async def test_work_without_a_pull_request_needs_no_merge(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    task = await task_factory(project_id=project.id, status="resolved")
    db_session.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_A}"))
    await db_session.flush()
    assert await merge_hold(db_session, task) is None


@pytest.mark.parametrize("history", ["link-only", "newest-run-without-pull"])
async def test_a_link_or_an_older_submission_never_holds_work_delivered_without_a_pull_request(
    db_session, task_factory, actor_factory, history,
):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _observe(link, "closed")  # an abandoned pull request that stays linked for reference
    if history == "link-only":
        for run in (await db_session.scalars(select(AgentRun).where(AgentRun.task_id == task.id))).all():
            await db_session.delete(run)
    else:
        db_session.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                                commit_url=f"{REPO}/commit/{SHA_B}"))
    await db_session.flush()
    assert await merge_hold(db_session, task) is None


async def test_a_merge_of_a_submission_without_its_commit_stays_unconfirmed(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    run = await db_session.scalar(select(AgentRun).where(AgentRun.task_id == task.id))
    run.commit_url = None
    _observe(link, "merged")
    await db_session.flush()
    hold = await merge_hold(db_session, task)
    assert (hold["reason"], hold["submitted_sha"], hold["observed_head_sha"]) == ("unconfirmed", None, SHA_A)
    assert "names no commit" in hold["message"]


@databases
async def test_a_bulk_close_reports_the_hold_for_each_task(db_session, db_session_factory, task_factory, actor_factory,
                                                           monkeypatch):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "resolved"
    _observe(link, "open")
    await db_session.commit()
    task_id, version = task.id, task.version
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as browser:
        for dry_run in (True, False):
            response = await browser.post("/api/tasks/bulk-operations", json={
                "task_ids": [task_id], "action": "change_status", "payload": {"status": "closed"},
                "dry_run": dry_run, "expected_versions": {str(task_id): version}})
            body = response.json() if dry_run else response.json()["detail"]
            assert response.status_code == (200 if dry_run else 400), response.text
            result, = body["results"]
            assert result["outcome"] == "failed" and result["merge_hold"]["reason"] == "open"
    await db_session.refresh(task)
    assert task.status == "resolved"


async def test_the_submitted_pull_request_is_the_delivery_and_must_be_linked(db_session, task_factory, actor_factory):
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    _observe(link, "closed")
    # A later submission moved the delivery to a replacement pull request that is not linked yet.
    db_session.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_B}", pr_url=f"{REPO}/pull/40"))
    await db_session.flush()
    hold = await merge_hold(db_session, task)
    assert (hold["reason"], hold["external_key"], hold["submitted_sha"]) == ("not_linked", "example/project#40", SHA_B)


@asynccontextmanager
async def agent_api(transport, factory, monkeypatch):
    """Call an agent command through REST or MCP; a refusal returns its error text."""
    monkeypatch.setattr(database, "async_session_maker", factory)
    monkeypatch.setattr(mcp_server, "_session_factory", factory)
    server = mcp_server.create_mcp_server() if transport == "mcp" else None
    application = mcp_server.MCPAgentKeyMiddleware(server.streamable_http_app()) if server else app
    async with server.session_manager.run() if server else nullcontext():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=application), base_url="http://localhost:8001") as http:
            async def call(key, tool, method, path, *, arguments=None, body=None, receipt=None):
                headers = {"X-Agent-API-Key": key}
                command = {"idempotency_key": receipt, "rationale": "Merge-gated review", "correlation_id": receipt}
                if server:
                    args = dict(arguments or {})
                    if body is not None:
                        args.update(payload=body, **command)
                    headers["Accept"] = "application/json, text/event-stream"
                    response = await http.post("/", headers=headers, json={
                        "jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": args}})
                    assert response.status_code == 200, response.text
                    result = response.json()["result"]
                    if result.get("isError"):
                        return False, result["content"][0]["text"]
                    return True, json.loads(result["content"][0]["text"])
                if receipt:
                    headers.update({"Idempotency-Key": receipt, "X-Agent-Rationale": command["rationale"],
                                    "X-Correlation-ID": receipt})
                response = await http.request(method, path, headers=headers, json=body)
                if response.status_code >= 400:
                    return False, f"{response.status_code} {response.text}"
                return True, response.json()
            yield call


async def _reviewed_delivery(db, task_factory, actor_factory, profile_factory, *, opened_head=SHA_A):
    """Resolved work with an open pull request, linked to a release, and a queued independent review."""
    project = await _project(db)
    task, link = await _delivery(db, task_factory, actor_factory, project)
    task.status = "resolved"
    release = Release(name="Merge-gated release", project_id=project.id, tasks=[task])
    db.add(release)
    await _merge_rule(db, project.id)
    _as(db, project)
    await _deliver_webhook(db, "opened", _delivery_payload("opened", FakeGitHub.payload(opened_head, "2026-07-01T10:00:00Z")))
    db.info.pop("authority", None)
    key = secrets.token_urlsafe()
    reviewer = await actor_factory(role="verifier", profile=await profile_factory(), api_key_hash=hash_api_key(key),
                                   scopes=json.dumps(["verification:read", "verification:write"]))
    await db.refresh(task)
    assignment = AgentTaskAssignment(task_id=task.id, actor_id=reviewer.id, purpose="verification",
                                     state="queued", task_version=task.version)
    db.add(assignment)
    await db.commit()
    for row in (project, task, link, release, assignment):
        await db.refresh(row)
    return project, task, link, release.id, assignment.id, key


async def _counts(db, release_id):
    from app.services.release_service import ReleaseService
    db.expire_all()
    counts = await ReleaseService(db).get_by_id(release_id)
    return counts.implemented_tasks, counts.accepted_tasks, counts.acceptance_unknown_tasks


def _verdict(assignment_id, version, verdict="pass"):
    body = {"assignment_id": assignment_id, "expected_task_version": version, "verdict": verdict,
            "evidence": {"pull_request": PR_URL, "reviewed_head": SHA_A}}
    if verdict == "reject":
        body["reason"] = "The export misses the header row"
    return body


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_review_before_merge_keeps_an_approval_that_closes_once_after_the_merge(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport,
):
    db = db_session
    project, task, link, release_id, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    reviewed_version = task.version
    async with agent_api(transport, db_session_factory, monkeypatch) as call:
        ok, verdict = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                 body=_verdict(assignment_id, reviewed_version), receipt="approve-open")
        assert ok, verdict
        # The pass is a non-closing approval: the task stays Implemented and nothing is accepted.
        assert verdict["task"]["status"] == "resolved" and not verdict["task"]["is_accepted"]
        assert verdict["task"]["merge_hold"]["reason"] == "open"
        assert verdict["review_assignment"]["state"] == "queued"
        receipt = verdict["merge_approval"]
        assert (receipt["state"], receipt["close_ready"], receipt["hold_reason"]) == ("pending", False, "open")
        assert (receipt["commit_sha"], receipt["reviewed_task_version"]) == (SHA_A, reviewed_version)
        assert receipt["merge_hold"]["reason"] == "open"
        approval_id = receipt["id"]
        assert await _counts(db, release_id) == (1, 0, 0)

        # The same receipt replays, and the reviewer can read it back.
        ok, replay = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                body=_verdict(assignment_id, reviewed_version), receipt="approve-open")
        assert ok and replay == verdict
        ok, read = await call(key, "agent_get_merge_approval", "GET",
                              f"/api/agent/me/reviews/{assignment_id}/merge-approval",
                              arguments={"assignment_id": assignment_id})
        assert ok and read["id"] == approval_id and read["state"] == "pending" and not read["close_ready"]

        close = {"assignment_id": assignment_id, "approval_id": approval_id}
        ok, refused = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                 body=close, receipt="close-early")
        assert not ok and "delivery_merge_pending" in refused

        # The merge of the reviewed head is observed; the merge alone closes nothing.
        await db.refresh(project)
        _as(db, project)
        await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged()))
        await db.refresh(task)
        assert task.status == "resolved" and task.accepted_at is None
        ok, read = await call(key, "agent_get_merge_approval", "GET",
                              f"/api/agent/me/reviews/{assignment_id}/merge-approval",
                              arguments={"assignment_id": assignment_id})
        assert ok and read["close_ready"] and read["merge_hold"] is None

        ok, closed = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                body=close, receipt="close-merged")
        assert ok, closed
        assert closed["task"]["status"] == "closed" and closed["task"]["is_accepted"]
        assert closed["review_assignment"]["state"] == "fulfilled"
        assert closed["merge_approval"]["state"] == "closed"
        ok, replay = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                body=close, receipt="close-merged")
        assert ok and replay == closed
        ok, again = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                               body=close, receipt="close-again")
        assert not ok

    assert await _counts(db, release_id) == (1, 1, 0)
    reviews = (await db.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task.id))).all()
    assert [(row.verdict, row.kind) for row in reviews] == [("accept", "review")]
    events = (await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == task.id, TaskEvent.event_type.in_(
        ("agent.verification_approval", "agent.verification_verdict"))).order_by(TaskEvent.id))).all()
    assert events == ["agent.verification_approval", "agent.verification_verdict"]
    approvals = (await db.scalars(select(TaskMergeApproval).where(TaskMergeApproval.task_id == task.id))).all()
    assert [(row.state, row.closed_task_version) for row in approvals] == [("closed", closed["task"]["version"])]


@databases
@pytest.mark.parametrize("change", ["resubmitted", "wrong-target", "stale-head"])
async def test_a_changed_delivery_or_an_unverified_merge_cannot_close_from_an_approval(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, change,
):
    db = db_session
    project, task, link, release_id, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    async with agent_api("rest", db_session_factory, monkeypatch) as call:
        ok, verdict = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                 body=_verdict(assignment_id, task.version), receipt="approve")
        assert ok, verdict
        approval_id = verdict["merge_approval"]["id"]
        if change == "resubmitted":
            # The worker submitted another commit after the approval; the old observation cannot make it eligible.
            db.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_B}", pr_url=PR_URL))
            await db.commit()
        _as(db, project)
        if change == "resubmitted":
            await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged(head=SHA_B)))
            expected, reason = "merge_approval_stale", "submission_changed"
        elif change == "wrong-target":
            await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged(base="release")))
            expected, reason = "delivery_merge_pending", None
        else:
            await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged(head=SHA_B)))
            expected, reason = "delivery_merge_pending", None
        ok, read = await call(key, "agent_get_merge_approval", "GET", f"/api/agent/me/reviews/{assignment_id}/merge-approval")
        assert ok and not read["close_ready"]
        if reason:
            assert read["state"] == "stale" and reason in read["stale_reasons"]
        else:
            assert read["merge_hold"]["reason"] == ("wrong_target" if change == "wrong-target" else "stale_head")
        ok, refused = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                 body={"assignment_id": assignment_id, "approval_id": approval_id}, receipt="close")
        assert not ok and expected in refused
    await db.refresh(task)
    assert task.status == "resolved" and task.accepted_at is None
    assert await _counts(db, release_id) == (1, 0, 0)


@databases
async def test_concurrent_closes_from_one_approval_close_once(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    import asyncio
    db = db_session
    project, task, link, release_id, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    async with agent_api("rest", db_session_factory, monkeypatch) as call:
        ok, verdict = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                 body=_verdict(assignment_id, task.version), receipt="approve")
        assert ok, verdict
        _as(db, project)
        await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged()))
        close = {"assignment_id": assignment_id, "approval_id": verdict["merge_approval"]["id"]}
        results = await asyncio.gather(*(
            call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                 body=close, receipt=f"close-{index}") for index in range(2)))
    assert sorted(ok for ok, _ in results) == [False, True], results
    db.info.pop("authority", None)
    assert await _counts(db, release_id) == (1, 1, 0)
    assert await db.scalar(select(func.count(TaskReviewRecord.id)).where(TaskReviewRecord.task_id == task.id)) == 1
    from app.models.task_status_log import TaskStatusLog
    assert await db.scalar(select(func.count(TaskStatusLog.id)).where(
        TaskStatusLog.task_id == task.id, TaskStatusLog.to_status == "closed")) == 1
    assert await db.scalar(select(func.count(TaskMergeApproval.id)).where(TaskMergeApproval.state == "closed")) == 1


@databases
async def test_merge_before_review_closes_on_the_verdict_and_a_rejection_is_never_held(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, link, release_id, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    _as(db, project)
    await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged()))
    await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged()))  # a duplicate delivery changes nothing
    db.info.pop("authority", None)
    await db.refresh(task)
    (await db.get(AgentTaskAssignment, assignment_id)).task_version = task.version
    await db.commit()
    await db.refresh(task)
    async with agent_api("mcp", db_session_factory, monkeypatch) as call:
        ok, verdict = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                 body=_verdict(assignment_id, task.version), receipt="after-merge")
        assert ok, verdict
        assert verdict["task"]["status"] == "closed" and "merge_approval" not in verdict
    assert await _counts(db, release_id) == (1, 1, 0)
    assert await db.scalar(select(TaskMergeApproval.id).where(TaskMergeApproval.task_id == task.id)) is None


@databases
async def test_a_rejection_while_the_pull_request_is_open_returns_the_work(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    _, task, _, release_id, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    async with agent_api("rest", db_session_factory, monkeypatch) as call:
        ok, verdict = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                 body=_verdict(assignment_id, task.version, "reject"), receipt="reject-open")
        assert ok, verdict
        assert verdict["task"]["status"] == "active" and "merge_approval" not in verdict


@databases
async def test_people_cannot_close_before_the_merge_and_their_accept_waits_for_it(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    from app.models.team_member import TeamMemberProfile
    db = db_session
    _, task, _, release_id, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    coordinator = TeamMemberProfile(display_name="Release coordinator", profile_kind="human")
    db.add(coordinator)
    await db.commit()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as browser:
        assert (await browser.put("/api/auth/local-profile", json={"profile_id": coordinator.id})).is_success
        plain = await browser.put(f"/api/tasks/{task.id}/status", json={"status": "closed", "expected_version": task.version})
        assert plain.status_code == 400 and "/review" in plain.json()["detail"], plain.text
        closed = await browser.put(f"/api/tasks/{task.id}/status", json={
            "status": "closed", "expected_version": task.version, "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision, "reason": "Looks right", "evidence": "Checked the change"})
        assert closed.status_code == 409, closed.text
        detail = closed.json()["detail"]
        assert detail["code"] == "delivery_merge_pending" and detail["merge_hold"]["reason"] == "open"
        assert detail["next_step"]["kind"] == "wait_for_delivery_merge"
        # A review accept is offered on the hold and records accepted, awaiting merge instead of closing.
        actions = (await browser.get(f"/api/tasks/{task.id}/actions")).json()["actions"]
        accept = next(item for item in actions if item["action"] == "accept_review")
        assert accept["allowed"] and accept["holds_for_merge"] and accept["merge_hold"]["reason"] == "open"
        reviewed = await browser.post(f"/api/tasks/{task.id}/review", json={
            "expected_version": task.version, "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision, "verdict": "accept", "reason": "Looks right"})
        assert reviewed.status_code == 200, reviewed.text
        assert reviewed.json()["status"] == "resolved" and reviewed.json()["merge_approval"]["approver_kind"] == "person"
        detail = (await browser.get(f"/api/tasks/{task.id}/detail")).json()["task"]
        assert detail["status"] == "resolved" and detail["merge_hold"]["reason"] == "open"
        view = (await browser.get(f"/api/tasks/{task.id}/github-reconciliation")).json()
        assert view["merge_hold"]["reason"] == "open" and view["merge_approval"]["state"] == "pending"
    assert await _counts(db, release_id) == (1, 0, 0)


async def test_owner_acceptance_waits_for_the_merge(managed_store):
    from tests.test_owner_override_acceptance import acceptance_body, owner_client, policy_scope
    from app.authority import internal_authority
    from app.services.external_link_service import ExternalLinkService

    factory, scenario, _, _ = managed_store
    task_id, _, _ = await policy_scope(managed_store)
    async with factory() as db:
        with internal_authority(db):
            await ExternalLinkService(db).create_task_github_link(task_id, PR_URL, commit=False)
            db.add(AgentRun(task_id=task_id, actor_id=scenario.actors[0], status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_A}", pr_url=PR_URL))
            await db.commit()
    async with owner_client(managed_store) as owner:
        refused = await owner.post(f"/api/tasks/{task_id}/owner-acceptance", json=await acceptance_body(factory, task_id))
        assert refused.status_code == 409, refused.text
        assert refused.json()["detail"]["merge_hold"]["reason"] == "unconfirmed"
    async with factory() as db:
        task = await db.get(Task, task_id)
        assert task.status == "resolved" and task.accepted_at is None


@databases
async def test_a_premature_closure_returns_to_implemented_with_its_history(
    db_session, db_session_factory, task_factory, actor_factory, monkeypatch,
):
    from app.models.team_member import TeamMemberProfile
    db = db_session
    project = await _project(db)
    task, link = await _delivery(db, task_factory, actor_factory, project)
    unlinked = await task_factory(project_id=project.id, status="closed")
    principal_id = None
    # A task closed before the gate existed: accepted while its pull request was still open.
    task.status, task.accepted_version = "closed", task.version
    task.accepted_at = task.resolved_at = utc_now()
    db.add(TaskReviewRecord(task_id=task.id, original_task_id=task.id, task_version=task.version, brief_revision=0,
                            artifact_revision=0, principal_id=principal_id, reviewed_task_version=task.version - 1,
                            verdict="accept", reason="Reviewed the open pull request", evidence="Read the diff"))
    _observe(link, "open")
    coordinator = TeamMemberProfile(display_name="Delivery owner", profile_kind="human")
    db.add(coordinator)
    await db.commit()
    monkeypatch.setattr(database, "async_session_maker", db_session_factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://localhost") as browser:
        assert (await browser.put("/api/auth/local-profile", json={"profile_id": coordinator.id})).is_success
        actions = (await browser.get(f"/api/tasks/{task.id}/actions")).json()["actions"]
        assert next(item for item in actions if item["action"] == "hold_for_merge")["allowed"]
        other = (await browser.get(f"/api/tasks/{unlinked.id}/actions")).json()["actions"]
        blocked = next(item for item in other if item["action"] == "hold_for_merge")
        assert not blocked["allowed"] and blocked["blockers"][0]["code"] == "delivery_merge_verified"
        before = (await browser.get(f"/api/tasks/{task.id}/reviews")).json()
        version = (await browser.get(f"/api/tasks/{task.id}")).json()["version"]
        repaired = await browser.post(f"/api/tasks/{task.id}/commands", json={
            "action": "hold_for_merge", "expected_version": version, "reason": "Closed before its pull request merged"})
        assert repaired.status_code == 200, repaired.text
        assert repaired.json()["status"] == "resolved" and not repaired.json()["is_accepted"]
        assert (await browser.get(f"/api/tasks/{task.id}/reviews")).json() == before
        timeline = (await browser.get(f"/api/tasks/{task.id}/timeline")).json()
        event, = [item for item in timeline["items"] if item["title"] == "task_hold_for_merge"]
        assert event["payload"]["previous_accepted_version"] == event["payload"]["previous_closed_version"] == version
        assert event["payload"]["merge_hold"]["reason"] == "open"
    await db.refresh(task)
    assert task.status == "resolved" and task.resolved_at is not None


async def test_the_pipeline_shows_the_merge_hold_and_the_contract_names_the_receipt(db_session, task_factory, actor_factory):
    from app.services.agent_service import AgentService
    project = await _project(db_session)
    task, link = await _delivery(db_session, task_factory, actor_factory, project)
    task.status = "resolved"
    _observe(link, "draft")
    await db_session.commit()
    pipeline = await AgentService(db_session).get_pipeline()
    waiting, = [item for item in pipeline["verification_required"] if item.id == task.id]
    assert waiting.merge_hold["reason"] == "draft"
    assert MERGE_APPROVAL_RECEIPT_FEATURE in agent_contract_features(include_skill_bundles=False)


# One next-step kind serves every hold, so the step names which remedy its sentence is.
_STAYS = "The work stays Implemented"
_PULL = "Pull request example/project#39"
_UNNAMED = ("The submission for pull request example/project#{number} names no commit, so no merged head can be confirmed"
            " as it. The work stays Implemented; submit the work again naming its commit.")


async def _held(db, task_factory, actor_factory, *, status=None, head=SHA_A, base="main", proof=False, commit=True):
    project = await _project(db)
    task, link = await _delivery(db, task_factory, actor_factory, project)
    await _merge_rule(db, project.id)
    if status is not None:
        _observe(link, status, head=head, base=base, proof=proof)
    if not commit:
        (await db.scalar(select(AgentRun).where(AgentRun.task_id == task.id))).commit_url = None
    await db.flush()
    return task


@pytest.mark.parametrize(("seen", "reason", "remedy", "message"), [
    ({"status": "draft"}, "draft", "draft",
     f"{_PULL} is still a draft. {_STAYS}; mark the pull request ready, merge it, then run GitHub catch-up."),
    ({"status": "open"}, "open", "open",
     f"{_PULL} is open and not merged yet. {_STAYS} until WorkChord observes the merge; merge it, then run GitHub"
     " catch-up."),
    ({"status": "closed"}, "closed_unmerged", "closed_unmerged",
     f"{_PULL} was closed without merging. {_STAYS}; reopen and merge the pull request, or replace the task."),
    ({}, "unconfirmed", "unconfirmed",
     "WorkChord has not observed a provider-confirmed merge of pull request example/project#39. The work stays"
     " Implemented; run GitHub catch-up once the pull request has merged."),
    ({"status": "merged", "proof": True, "commit": False}, "unconfirmed", "commit_unknown", _UNNAMED.format(number=39)),
    ({"status": "open", "commit": False}, "open", "commit_unknown", _UNNAMED.format(number=39)),
    ({"status": "merged", "proof": True, "base": "release"}, "wrong_target", "wrong_target",
     f"{_PULL} merged into release, not the project's target branch main. {_STAYS}; submit the work again with a pull"
     " request into the project's target branch, and have it reviewed again."),
    ({"status": "merged", "proof": True, "head": SHA_B}, "stale_head", "stale_head",
     f"The merged head of pull request example/project#39 is not the submitted commit {SHA_A}. {_STAYS}; submit the"
     " merged revision and have it reviewed again."),
], ids=["draft", "open", "closed", "unobserved", "merged-without-commit", "open-without-commit", "wrong-target",
        "stale-head"])
async def test_a_hold_names_the_remedy_of_its_sentence(db_session, task_factory, actor_factory, seen, reason, remedy,
                                                       message):
    hold = await merge_hold(db_session, await _held(db_session, task_factory, actor_factory, **seen))
    step = hold["next_step"]
    assert (hold["reason"], step["kind"], step["remedy"]) == (reason, "wait_for_delivery_merge", remedy)
    assert hold["message"] == message and message.endswith(step["message"])
    assert "reads" not in step


async def test_a_verified_merge_holds_nothing(db_session, task_factory, actor_factory):
    task = await _held(db_session, task_factory, actor_factory, status="merged", proof=True)
    assert await merge_hold(db_session, task) is None


@pytest.mark.parametrize(("commit", "remedy", "message"), [
    (True, "not_linked",
     "Pull request example/project#40 named by the submission is not linked to the task. The work stays Implemented;"
     " link the submitted pull request to the task and run GitHub catch-up."),
    (False, "commit_unknown", _UNNAMED.format(number=40)),
], ids=["with-commit", "without-commit"])
async def test_an_unlinked_submission_names_the_commit_first_when_it_has_none(
    db_session, task_factory, actor_factory, commit, remedy, message,
):
    task = await _held(db_session, task_factory, actor_factory, status="closed")
    db_session.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                            commit_url=f"{REPO}/commit/{SHA_B}" if commit else None, pr_url=f"{REPO}/pull/40"))
    await db_session.flush()
    hold = await merge_hold(db_session, task)
    assert (hold["reason"], hold["next_step"]["remedy"], hold["message"]) == ("not_linked", remedy, message)
    assert "reads" not in hold["next_step"]


async def test_too_many_links_name_their_own_remedy(db_session, task_factory, actor_factory):
    task = await _held(db_session, task_factory, actor_factory, commit=False)
    db_session.add_all([ExternalLink(entity_type="task", entity_id=task.id, provider="github",
                                     url=f"{REPO}/pull/{number}", metadata_json={"github_type": "pull_request"})
                        for number in range(100, 100 + MAX_BOUNDED_LIST_ITEMS)])
    await db_session.flush()
    hold = await merge_hold(db_session, task)
    assert (hold["reason"], hold["next_step"]["remedy"]) == ("too_many_links", "too_many_links")
    assert "reads" not in hold["next_step"]
    assert hold["message"] == ("The task links more pull requests than WorkChord can evaluate. The work stays"
                               " Implemented; remove pull request links that are not part of this delivery.")
