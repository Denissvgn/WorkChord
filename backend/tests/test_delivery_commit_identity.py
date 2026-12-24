"""A delivery without one full commit can neither hold a usable approval nor close its task."""

import asyncio
import json

import pytest
from sqlalchemy import func, select

from app.authority import Authority
from app.models.agent import AgentIdempotencyRecord, AgentRun, AgentTaskAssignment, TaskEvent
from app.models.identity import Principal, WorkspaceMembership
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.models.task_status_log import TaskStatusLog
from app.refusal_next_steps import ReviewRefused, next_step_for
from app.schemas.task_brief import TaskReviewWrite
from app.services.accepted_prerequisites import awaiting_merge_approval, awaiting_merge_approvals
from app.services.delivery_evidence import delivery_evidence
from app.services.delivery_merge_gate import current_submission, current_submissions, merge_hold, submitted_commit
from app.services.execution_planning_window import task_context
from app.services.review_workload import closure_assignments
from app.services.task_brief_service import TaskBriefService
from app.utils.github_links import GitHubLinkError, commit_url_sha, full_commit_sha, parse_github_url, pull_request_key
from app.utils.time import utc_now
from tests.test_delivery_merge_gate import _merged, _observe, _reviewed_delivery, _verdict, agent_api
from tests.test_github_reconciliation import (  # noqa: F401
    MERGE, PR_URL, REPO, SHA_A, SHA_B, _as, _deliver_webhook, _delivery, _delivery_payload, _project, github,
)
from tests.test_held_acceptance import _accept, _merge, _reviewer
from tests.test_review_provenance_transports import databases
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401

COMMIT_A, COMMIT_B = f"{REPO}/commit/{SHA_A}", f"{REPO}/commit/{SHA_B}"
STEP = "resubmit_identified_delivery"
# What a submission with a pull request may carry instead of one full commit: (commit_url, artifact_links).
UNIDENTIFIED = {
    "missing": (None, None),
    "empty": ("", None),
    "short-sha": (f"{REPO}/commit/{SHA_A[:12]}", None),
    "not-hexadecimal": (f"{REPO}/commit/{'g' * 40}", None),
    "too-long": (f"{REPO}/commit/{SHA_A}a", None),
    "patch-suffix": (f"{COMMIT_A}.patch", None),
    "branch": (f"{REPO}/tree/main", None),
    "bare-sha": (SHA_A, None),
    "unparseable": ("https://[github.com/example", '["https://[github.com/example"]'),
    "conflicting-artifacts": (None, json.dumps([COMMIT_A, COMMIT_B])),
    "artifacts-not-a-list": (None, "7"),
    "artifacts-not-json": (None, "{"),
}
unidentified = pytest.mark.parametrize(("commit_url", "artifacts"), UNIDENTIFIED.values(), ids=UNIDENTIFIED)


@pytest.mark.parametrize(("value", "expected"), [
    (SHA_A, SHA_A), (SHA_A.upper(), SHA_A), ("0" * 64, "0" * 64),
    (None, None), ("", None), (SHA_A[:7], None), (SHA_A + "a", None), (SHA_A + "\n", None), ("g" * 40, None), (7, None),
])
def test_only_a_full_commit_sha_is_usable(value, expected):
    assert full_commit_sha(value) == expected


@pytest.mark.parametrize(("url", "expected"), [
    (COMMIT_A, SHA_A),
    (f"{REPO}/commit/{SHA_A.upper()}", SHA_A),
    (f"{COMMIT_A}/", SHA_A),
    (f"{COMMIT_A}?diff=split#file", SHA_A),
    (f"{PR_URL}/commits/{SHA_A}", SHA_A),
    ("https://github.com/fork/project/commit/" + SHA_A, SHA_A),
    ("https://gitlab.com/example/project/commit/" + SHA_A, None),
    (f"{COMMIT_A}/checks", None),
    (PR_URL, None),
    (f"{REPO}/pull/²", None),
    *[(url, None) for url, _ in UNIDENTIFIED.values()],
])
def test_one_parser_reads_the_commit_of_a_url(url, expected):
    assert commit_url_sha(url) == expected
    assert submitted_commit(AgentRun(commit_url=url)) == expected


def test_a_url_that_cannot_be_split_is_an_unsupported_link():
    for url in ("https://[github.com/example", f"{REPO}/pull/²"):
        with pytest.raises(GitHubLinkError):
            parse_github_url(url)
        assert pull_request_key(url) is None


async def _run(db, task_id):
    return await db.scalar(select(AgentRun).where(AgentRun.task_id == task_id).order_by(AgentRun.id.desc()).limit(1))


async def _unidentify(db, task_id, commit_url=None, artifacts=None):
    run = await _run(db, task_id)
    run.commit_url, run.artifact_links = commit_url, artifacts or "[]"
    await db.commit()


async def _resubmit(db, task_id, actor_factory, commit_url=COMMIT_A):
    db.add(AgentRun(task_id=task_id, actor_id=(await actor_factory()).id, status="succeeded",
                    commit_url=commit_url, pr_url=PR_URL))
    await db.commit()


async def _approvals(db, task_id):
    return (await db.scalars(select(TaskMergeApproval).where(TaskMergeApproval.task_id == task_id)
                             .order_by(TaskMergeApproval.id).execution_options(populate_existing=True))).all()


async def _closures(db, task_id):
    return await db.scalar(select(func.count(TaskStatusLog.id)).where(
        TaskStatusLog.task_id == task_id, TaskStatusLog.to_status == "closed"))


async def _assert_open(db, task_id):
    stored = await db.get(Task, task_id, populate_existing=True)
    assert stored.status == "resolved" and stored.accepted_at is None
    assert await _closures(db, task_id) == 0
    assert await db.scalar(select(TaskReviewRecord.id).where(TaskReviewRecord.task_id == task_id)) is None


async def _stored_approval(db, task, *, kind, commit_sha, pr_url=PR_URL, assignment_id=None):
    """A pending approval as an earlier server stored it."""
    principal = Principal(kind="human", display_name="Earlier approver")
    db.add(principal)
    await db.flush()
    db.add(WorkspaceMembership(principal_id=principal.id, role="operator"))
    assignment = await db.get(AgentTaskAssignment, assignment_id) if kind == "agent" else None
    run = await _run(db, task.id)
    approval = TaskMergeApproval(
        task_id=task.id, approver_kind=kind, assignment_id=assignment.id if assignment else None,
        actor_id=assignment.actor_id if assignment else None, principal_id=principal.id,
        reviewed_task_version=task.version, brief_revision=task.brief_revision, artifact_revision=task.artifact_revision,
        task_context_digest=task_context(task), run_id=run.id, commit_sha=commit_sha, pr_url=pr_url, hold_reason="open",
        reason="Approved earlier", override_reason="Approved earlier" if kind == "operator" else None,
        evidence={"review_evidence": "Read the diff"}, state="pending", created_at=utc_now())
    db.add(approval)
    await db.commit()
    return approval.id


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_verifier_pass_is_refused_until_the_work_names_its_commit(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport,
):
    db = db_session
    project, task, _, _, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id, version = task.id, task.version
    await _unidentify(db, task_id)

    async with agent_api(transport, db_session_factory, monkeypatch) as call:
        async def verdict(receipt):
            return await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                              body=_verdict(assignment_id, version), receipt=receipt)

        for _ in range(2):  # a repeated request is refused like the first one
            ok, refused = await verdict("no-commit")
            assert not ok and "delivery_unidentified" in refused and STEP in refused, refused
        assert await _approvals(db, task_id) == []
        assert (await db.get(AgentTaskAssignment, assignment_id, populate_existing=True)).state == "queued"
        assert await db.scalar(select(TaskEvent.id).where(
            TaskEvent.task_id == task_id, TaskEvent.event_type == "agent.verification_approval")) is None

        await _resubmit(db, task_id, actor_factory)
        ok, approved = await verdict("with-commit")
        assert ok, approved
        receipt = approved["merge_approval"]
        assert (receipt["state"], receipt["commit_sha"], receipt["stale_reasons"], receipt["next_step"]) == (
            "pending", SHA_A, [], None)
        await _merge(db, project)
        close = {"assignment_id": assignment_id, "approval_id": receipt["id"]}
        ok, closed = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                body=close, receipt="close")
        assert ok and closed["task"]["status"] == "closed", closed
    await _merge(db, project, delivery="repeated")
    assert await _closures(db, task_id) == 1


@databases
async def test_a_verifier_can_still_request_changes_without_a_commit(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    _, task, _, _, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    await _unidentify(db, task.id)
    async with agent_api("rest", db_session_factory, monkeypatch) as call:
        ok, rejected = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                  body=_verdict(assignment_id, task.version, "reject"), receipt="reject")
    assert ok and rejected["task"]["status"] == "active", rejected


@unidentified
async def test_no_accept_is_recorded_for_a_submission_without_one_commit(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, commit_url, artifacts,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    await _unidentify(db, task_id, commit_url, artifacts)
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        # The refusal is known before anybody tries, and requesting changes stays possible.
        actions = {item["action"]: item for item in (await browser.get(f"/api/tasks/{task_id}/actions")).json()["actions"]}
        accept = actions["accept_review"]
        assert not accept["allowed"] and actions["review"]["allowed"]
        assert [(item["code"], item["next_step"]["kind"]) for item in accept["blockers"]] == [("delivery_unidentified", STEP)]
        refused = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert refused.status_code == 422, refused.text
        assert refused.json()["detail"]["code"] == "delivery_unidentified"
        assert refused.json()["detail"]["next_step"] == next_step_for("delivery_unidentified", task_id=task_id)
        assert (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"].get("merge_approval") is None
    assert await _approvals(db, task_id) == []

    # Its merge closes nothing, however often it is observed.
    for delivery in ("merged", "again"):
        assert (await _merge(db, project, delivery=delivery)).accepted
    await _assert_open(db, task_id)
    hold = await merge_hold(db, await db.get(Task, task_id))
    assert hold["submitted_sha"] is None and "names no commit" in hold["message"]


@databases
async def test_an_operator_override_cannot_hold_an_unidentified_delivery(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory,
):
    db = db_session
    _, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    operator = Principal(kind="human", display_name="Release operator")
    db.add(operator)
    await db.flush()
    db.add(WorkspaceMembership(principal_id=operator.id, role="operator"))
    task_id, data, operator_id = task.id, TaskReviewWrite(**_accept(task)), operator.id
    await _unidentify(db, task_id, f"{REPO}/commit/{SHA_A[:12]}")
    db.info["authority"] = Authority(operator_id, "human", workspace_role="operator", review_override=True,
                                     reason="Holding the export for its release merge")
    try:
        with pytest.raises(ReviewRefused) as refused:
            await TaskBriefService(db).review_or_hold(task_id, data)
        assert refused.value.code == "delivery_unidentified"
        await db.rollback()
    finally:
        db.info.pop("authority", None)
    assert await _approvals(db, task_id) == []


@databases
@pytest.mark.parametrize("kind", ["agent", "person", "operator"])
@pytest.mark.parametrize("commit_sha", [None, "", SHA_A[:12]], ids=["missing", "empty", "short"])
async def test_a_stored_approval_without_a_commit_is_stale_everywhere_and_closes_nothing(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, kind, commit_sha,
):
    db = db_session
    project, task, _, _, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    await _unidentify(db, task_id)
    await db.refresh(task)
    iteration_id = task.iteration_id
    approval_id = await _stored_approval(db, task, kind=kind, commit_sha=commit_sha, assignment_id=assignment_id)

    def explained(receipt):
        assert (receipt["id"], receipt["state"], receipt["close_ready"]) == (approval_id, "stale", False)
        assert receipt["stale_reasons"] == ["delivery_unidentified"]
        assert receipt["next_step"]["kind"] == STEP and "one full GitHub commit URL" in receipt["next_step"]["message"]

    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        async def read_all():
            detail = (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"]
            explained(detail["merge_approval"])
            assert not detail["accepted_awaiting_merge"]
            explained((await browser.get(f"/api/tasks/{task_id}/github-reconciliation")).json()["merge_approval"])
            for path in (f"/api/tasks/{task_id}", f"/api/tasks/{task_id}/actions", "/api/agent/pipeline",
                         f"/api/iterations/{iteration_id}/tasks", f"/api/iterations/{iteration_id}/gantt",
                         "/api/tasks/review-queue", f"/api/tasks/{task_id}/timeline"):
                response = await browser.get(path)
                assert response.status_code == 200, (path, response.text)
            assert not (await browser.get(f"/api/tasks/{task_id}")).json()["accepted_awaiting_merge"]

        await read_all()
        stored = await db.get(Task, task_id, populate_existing=True)
        # Nothing may start on it, and one task and several tasks read alike.
        assert await awaiting_merge_approval(db, stored, for_start=True) is None
        assert await awaiting_merge_approvals(db, [stored]) == {}
        assert (await delivery_evidence(db, [stored]))[task_id].review.state != "approved"
        await _merge(db, project)
        await _merge(db, project, delivery="again")
        await read_all()

    if kind == "agent":
        # The review is due again instead of waiting for a close that can never come.
        assert await closure_assignments(db, [(await db.get(AgentTaskAssignment, assignment_id)).actor_id],
                                         verdict_queue=True) == set()
        async with agent_api("rest", db_session_factory, monkeypatch) as call:
            ok, read = await call(key, "agent_get_merge_approval", "GET", f"/api/agent/me/reviews/{assignment_id}/merge-approval")
            assert ok
            explained(read)
            ok, refused = await call(key, "agent_close_review_after_merge", "POST", "/api/agent/me/reviews/merge-close",
                                     body={"assignment_id": assignment_id, "approval_id": approval_id}, receipt="close")
            assert not ok and "merge_approval_stale" in refused and STEP in refused, refused
    await _assert_open(db, task_id)
    assert [row.state for row in await _approvals(db, task_id)] == ["pending"]


@databases
@pytest.mark.parametrize("transport", ["rest", "mcp"])
async def test_a_replayed_verdict_without_a_commit_closes_nothing_and_adds_no_approval(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, transport,
):
    db = db_session
    project, task, _, _, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id, body = task.id, _verdict(assignment_id, task.version)
    async with agent_api(transport, db_session_factory, monkeypatch) as call:
        async def verdict(receipt):
            return await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                              body=body, receipt=receipt)

        ok, first = await verdict("pass")
        assert ok, first
        # The verdict as an earlier server stored it: no commit, and a receipt that knows no next step.
        approval_id = first["merge_approval"]["id"]
        await _unidentify(db, task_id)
        (await db.get(TaskMergeApproval, approval_id, populate_existing=True)).commit_sha = None
        record = await db.scalar(select(AgentIdempotencyRecord).where(
            AgentIdempotencyRecord.operation == "verification.verdict", AgentIdempotencyRecord.idempotency_key == "pass"))
        payload = json.loads(record.response_payload)
        receipt = payload["response"]["merge_approval"]
        receipt["commit_sha"] = None
        receipt.pop("next_step")
        record.response_payload = json.dumps(payload)
        await db.commit()

        async def read_after_replay():
            ok, replayed = await verdict("pass")
            # The stored answer comes back as it was given; only a read tells the present state.
            assert ok, replayed
            assert (replayed["merge_approval"]["id"], replayed["merge_approval"]["state"]) == (approval_id, "pending")
            assert [(row.id, row.state) for row in await _approvals(db, task_id)] == [(approval_id, "pending")]
            await _assert_open(db, task_id)
            assert (await db.get(AgentTaskAssignment, assignment_id, populate_existing=True)).state == "queued"
            ok, read = await call(key, "agent_get_merge_approval", "GET",
                                  f"/api/agent/me/reviews/{assignment_id}/merge-approval",
                                  arguments={"assignment_id": assignment_id})
            assert ok, read
            async with _reviewer(db, db_session_factory, monkeypatch) as browser:
                detail = (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"]["merge_approval"]
            for view in (read, detail):
                assert (view["id"], view["state"], view["stale_reasons"], view["next_step"]["kind"]) == (
                    approval_id, "stale", ["delivery_unidentified"], STEP)

        await read_after_replay()
        # A new request with the same verdict is no replay, and it is refused.
        ok, refused = await verdict("pass-again")
        assert not ok and "delivery_unidentified" in refused, refused
        assert len(await _approvals(db, task_id)) == 1
        # A merge between two replays changes nothing either.
        await _merge(db, project)
        await read_after_replay()


async def test_an_approval_that_names_no_pull_request_never_matches_work_without_one(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, link, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    run = await _run(db, task_id)
    run.commit_url = run.pr_url = None
    await db.commit()
    await _stored_approval(db, task, kind="person", commit_sha=None, pr_url="not a link")
    # Both sides are empty now, and nothing holds work delivered without a pull request.
    assert await merge_hold(db, task) is None
    await _merge(db, project)
    await _assert_open(db, task_id)


@databases
async def test_a_new_accept_after_resubmission_replaces_an_unidentified_approval_and_closes_once(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    await _unidentify(db, task_id)
    await db.refresh(task)
    old_id = await _stored_approval(db, task, kind="person", commit_sha=None)
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        refused = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert refused.status_code == 422 and refused.json()["detail"]["code"] == "delivery_unidentified"
        await _resubmit(db, task_id, actor_factory)
        # The submission is identified now; only the old approval still names no commit.
        stale = (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"]["merge_approval"]
        assert (stale["id"], stale["state"]) == (old_id, "stale")
        assert stale["stale_reasons"] == ["submission_changed", "delivery_unidentified"]
        accepted = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert accepted.status_code == 200, accepted.text
        new = accepted.json()["merge_approval"]
        assert new["id"] != old_id and (new["state"], new["commit_sha"]) == ("pending", SHA_A)
        again = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert again.json()["merge_approval"]["id"] == new["id"]
    for delivery in ("merged", "again"):
        await _merge(db, project, delivery=delivery)
    assert (await db.get(Task, task_id, populate_existing=True)).status == "closed"
    assert await _closures(db, task_id) == 1
    assert [(row.id, row.state) for row in await _approvals(db, task_id)] == [(old_id, "pending"), (new["id"], "closed")]


@databases
async def test_an_accept_after_the_merge_does_not_redeem_an_unidentified_approval(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        held = (await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))).json()["merge_approval"]
        # The same approver's approval as an earlier server stored it, then an identified submission that merged.
        (await db.get(TaskMergeApproval, held["id"], populate_existing=True)).commit_sha = None
        await db.commit()
        await _merge(db, project)
        await _assert_open(db, task_id)
        stored = await db.get(Task, task_id, populate_existing=True)
        accepted = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(stored))
        assert accepted.status_code == 200 and accepted.json()["status"] == "closed", accepted.text
        view = (await browser.get(f"/api/tasks/{task_id}/github-reconciliation")).json()["merge_approval"]
        # The new review closed the work, not the approval, and closed work has nothing to resubmit.
        assert (view["state"], view["next_step"]) == ("stale", None)
    assert [(row.state, row.closed_task_version) for row in await _approvals(db, task_id)] == [("pending", None)]
    assert await _closures(db, task_id) == 1


@databases
@pytest.mark.parametrize("artifacts", [
    [f"{REPO}/commit/{SHA_A}"], [COMMIT_A, f"{REPO}/commit/{SHA_A.upper()}/", PR_URL, "https://example.com/report"],
], ids=["one", "spellings-of-one"])
async def test_a_single_artifact_commit_is_approved_and_closes_once(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, artifacts,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    await _unidentify(db, task_id, None, json.dumps(artifacts))
    assert await current_submission(db, task_id) == ("example/project#39", SHA_A)
    assert await current_submissions(db, [task_id]) == {task_id: ("example/project#39", SHA_A)}
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        accepted = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
        assert accepted.status_code == 200, accepted.text
        receipt = accepted.json()["merge_approval"]
        assert (receipt["state"], receipt["commit_sha"]) == ("pending", SHA_A)
    for delivery in ("merged", "again"):
        await _merge(db, project, delivery=delivery)
    assert (await db.get(Task, task_id, populate_existing=True)).status == "closed"
    assert await _closures(db, task_id) == 1


@pytest.mark.parametrize(("head", "base", "expected"), [
    (SHA_B, "main", "stale_head"), (SHA_A, "release", "wrong_target"), (None, "main", "stale_head"),
    (SHA_A[:12], "main", "stale_head"),
])
async def test_an_approved_single_artifact_stays_held_on_another_head_or_branch(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, head, base, expected,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    await _unidentify(db, task_id, None, json.dumps([COMMIT_A]))
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        assert (await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))).status_code == 200
    _as(db, project)
    await _deliver_webhook(db, "merged", _delivery_payload("closed", _merged(head=head, base=base)))
    db.info.pop("authority", None)
    await _assert_open(db, task_id)
    assert (await merge_hold(db, await db.get(Task, task_id)))["reason"] == expected


@pytest.mark.parametrize("merge_sha", [None, "", MERGE[:12], "main"])
async def test_a_merge_observation_without_a_full_merge_commit_confirms_nothing(
    db_session, task_factory, actor_factory, merge_sha,
):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    _observe(link, "merged")
    assert await merge_hold(db_session, task) is None
    link.github_merge_observation = {**link.github_merge_observation, "merge_commit_sha": merge_sha}
    await db_session.flush()
    assert (await merge_hold(db_session, task))["reason"] == "unconfirmed"


async def test_a_commit_of_another_repository_never_confirms_a_different_head(db_session, task_factory, actor_factory):
    task, link = await _delivery(db_session, task_factory, actor_factory, await _project(db_session))
    _observe(link, "merged", head=SHA_A)
    run = await _run(db_session, task.id)
    run.commit_url = f"https://github.com/other/library/commit/{SHA_B}"
    await db_session.flush()
    assert (await merge_hold(db_session, task))["reason"] == "stale_head"
    # A pull request from a fork delivers the same commit under the fork's address.
    run.commit_url = f"https://github.com/fork/project/commit/{SHA_A}"
    await db_session.flush()
    assert await merge_hold(db_session, task) is None


@databases
@pytest.mark.parametrize("reviewer", ["agent", "person"])
@pytest.mark.parametrize("commit_url", [None, f"{REPO}/commit/{SHA_A[:12]}"], ids=["no-commit", "short-commit"])
async def test_work_without_a_pull_request_needs_no_commit_to_be_accepted(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, reviewer, commit_url,
):
    db = db_session
    _, task, _, _, assignment_id, key = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    run = await _run(db, task_id)
    run.commit_url, run.pr_url = commit_url, None
    await db.commit()
    if reviewer == "agent":
        async with agent_api("rest", db_session_factory, monkeypatch) as call:
            ok, body = await call(key, "agent_submit_review_verdict", "POST", "/api/agent/me/reviews/verdict",
                                  body=_verdict(assignment_id, task.version), receipt="accept")
            assert ok and body["task"]["status"] == "closed", body
    else:
        async with _reviewer(db, db_session_factory, monkeypatch) as browser:
            actions = (await browser.get(f"/api/tasks/{task_id}/actions")).json()["actions"]
            assert next(item for item in actions if item["action"] == "accept_review")["allowed"]
            accepted = await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))
            assert accepted.status_code == 200 and accepted.json()["status"] == "closed", accepted.text
    assert await _approvals(db, task_id) == []


async def test_work_without_any_run_is_accepted_as_before(
    db_session, db_session_factory, task_factory, monkeypatch,
):
    db = db_session
    task = await task_factory(project_id=(await _project(db)).id, status="resolved")
    await db.commit()
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        accepted = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert accepted.status_code == 200 and accepted.json()["status"] == "closed", accepted.text


@databases
@pytest.mark.parametrize("identified", [True, False], ids=["identified", "unidentified"])
async def test_racing_merge_observations_close_an_identified_delivery_once_and_no_other(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, identified,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        assert (await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))).status_code == 200
    if not identified:
        (await _approvals(db, task_id))[0].commit_sha = None
        await _unidentify(db, task_id)

    async def observe(delivery):
        async with db_session_factory() as session:
            _as(session, project)
            return await _deliver_webhook(session, delivery, _delivery_payload("closed", _merged()))

    results = await asyncio.gather(*(observe(f"race-{index}") for index in range(3)))
    assert all(result.accepted for result in results)
    await db.rollback()
    assert await _closures(db, task_id) == (1 if identified else 0)
    assert (await db.get(Task, task_id, populate_existing=True)).status == ("closed" if identified else "resolved")
    assert [row.state for row in await _approvals(db, task_id)] == ["closed" if identified else "pending"]


async def test_a_catch_up_closes_from_an_identified_approval_only(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch, github,  # noqa: F811
):
    from app.services.github_reconciliation_service import GitHubReconciliationService
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        assert (await browser.post(f"/api/tasks/{task_id}/review", json=_accept(task))).status_code == 200
    (await _approvals(db, task_id))[0].commit_sha = None
    await _unidentify(db, task_id)
    github.pull = _merged()
    _as(db, project)
    view = await GitHubReconciliationService(db).catch_up(task_id)
    assert (view["task_status"], view["merge_approval"]["state"]) == ("resolved", "stale")
    assert view["merge_approval"]["stale_reasons"] == ["delivery_unidentified"]
    (await _approvals(db, task_id))[0].commit_sha = SHA_A.upper()
    await _unidentify(db, task_id, COMMIT_A)
    for _ in range(2):
        view = await GitHubReconciliationService(db).catch_up(task_id)
        assert view["task_status"] == "closed"
    db.info.pop("authority", None)
    assert await _closures(db, task_id) == 1
