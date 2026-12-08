"""A person or an operator records accepted, awaiting merge; the task closes when the merge is verified.

The independent reviewer may accept work whose delivery pull request is not merged yet, and an
operator may with the review override and a written reason. The accept keeps the work Implemented
with a receipt for the exact delivery; the verified merge of that delivery closes it under the
approver's own authority. Work that depends on it starts only once it closed.
"""

import json
from contextlib import asynccontextmanager

import httpx
import pytest
from sqlalchemy import select

from app import database
from app.authority import Authority, AuthorityError
from app.main import app
from app.models.agent import AgentRun, TaskEvent
from app.models.delivery_dependency import DeliveryDependency
from app.models.identity import Principal, WorkspaceMembership
from app.models.project import Project
from app.models.task import Task
from app.models.task_brief import TaskReviewRecord
from app.models.task_merge_approval import TaskMergeApproval
from app.models.team_member import TeamMemberProfile
from app.schemas.task_brief import TaskReviewWrite
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.task_brief_service import TaskBriefService
from app.services.task_service import TaskService
from tests.test_delivery_merge_gate import _counts, _merged, _reviewed_delivery
from tests.test_github_reconciliation import REPO, SHA_A, SHA_B, _as, _deliver_webhook, _delivery_payload
from tests.test_review_provenance_transports import databases
from tests.test_team_pm_dispatch import db_session_factory  # noqa: F401


def _accept(task, reason="Checked the export against the brief"):
    return {"expected_version": task.version, "brief_revision": task.brief_revision,
            "artifact_revision": task.artifact_revision, "verdict": "accept", "reason": reason,
            "evidence": "Ran the export and read the diff"}


@asynccontextmanager
async def _reviewer(db, factory, monkeypatch, name="Independent reviewer"):
    """A trusted-local browser working as a person profile that did not contribute to the work."""
    profile = TeamMemberProfile(display_name=name, profile_kind="human")
    db.add(profile)
    await db.commit()
    monkeypatch.setattr(database, "async_session_maker", factory)
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="https://test") as browser:
        assert (await browser.put("/api/auth/local-profile", json={"profile_id": profile.id})).is_success
        yield browser


async def _merge(db, project, *, head=SHA_A, delivery="merged"):
    await db.refresh(project)
    _as(db, project)
    response = await _deliver_webhook(db, f"{delivery}-{head[:4]}", _delivery_payload("closed", _merged(head=head)))
    db.info.pop("authority", None)
    db.expire_all()
    return response


async def _event_types(db, task_id):
    return (await db.scalars(select(TaskEvent.event_type).where(TaskEvent.task_id == task_id, TaskEvent.event_type.like(
        "held_acceptance%")).order_by(TaskEvent.id))).all()


@databases
async def test_a_person_accept_on_a_merge_hold_returns_a_receipt_and_closes_when_the_merge_is_verified(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, release_id, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        reviewed = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert reviewed.status_code == 200, reviewed.text
        body = reviewed.json()
        # Accepted, awaiting merge: the task stays Implemented and nothing counts as accepted yet.
        assert body["status"] == "resolved" and not body["is_accepted"] and body["accepted_awaiting_merge"]
        assert body["merge_hold"]["reason"] == "open"
        receipt = body["merge_approval"]
        assert (receipt["approver_kind"], receipt["state"], receipt["close_ready"]) == ("person", "pending", False)
        assert (receipt["assignment_id"], receipt["actor_id"], receipt["override_reason"]) == (None, None, None)
        assert receipt["principal_id"] is not None and receipt["commit_sha"] == SHA_A
        assert (receipt["hold_reason"], receipt["reviewed_task_version"]) == ("open", task.version)

        # A repeated accept of the same delivery keeps the first receipt.
        again = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert again.status_code == 200 and again.json()["merge_approval"]["id"] == receipt["id"], again.text
        detail = (await browser.get(f"/api/tasks/{task.id}/detail")).json()["task"]
        assert detail["accepted_awaiting_merge"] and detail["merge_approval"]["id"] == receipt["id"]
        listed = (await browser.get(f"/api/tasks/{task.id}")).json()
        assert listed["accepted_awaiting_merge"] and listed["agent_readiness"]["stage"] == "waiting_on_merge"
    assert await _counts(db, release_id) == (1, 0, 0)

    await _merge(db, project)
    closed = await db.get(Task, task_id)
    assert closed.status == "closed" and closed.accepted_version == closed.version
    assert closed.accepted_by_principal_id == receipt["principal_id"]
    reviews = (await db.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task_id))).all()
    assert [(row.verdict, row.kind, row.principal_id, row.reason, row.evidence) for row in reviews] == [
        ("accept", "review", receipt["principal_id"], "Checked the export against the brief",
         "Ran the export and read the diff")]
    approval = await db.get(TaskMergeApproval, receipt["id"])
    assert (approval.state, approval.closed_task_version) == ("closed", closed.version)
    assert await _event_types(db, task_id) == ["held_acceptance_recorded", "held_acceptance_closed"]
    assert await _counts(db, release_id) == (1, 1, 0)


@databases
async def test_a_changed_candidate_makes_a_held_acceptance_stale(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, release_id, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        reviewed = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert reviewed.status_code == 200, reviewed.text
        approval_id = reviewed.json()["merge_approval"]["id"]
        # The worker submits another commit after the accept: the receipt no longer describes the work.
        db.add(AgentRun(task_id=task.id, actor_id=(await actor_factory()).id, status="succeeded",
                        commit_url=f"{REPO}/commit/{SHA_B}", pr_url=reviewed.json()["merge_approval"]["pr_url"]))
        await db.commit()
        await _merge(db, project, head=SHA_B)
        view = (await browser.get(f"/api/tasks/{task_id}/github-reconciliation")).json()
        assert view["merge_hold"] is None
        receipt = view["merge_approval"]
        assert receipt["id"] == approval_id and receipt["state"] == "stale" and not receipt["close_ready"]
        assert "submission_changed" in receipt["stale_reasons"]
        detail = (await browser.get(f"/api/tasks/{task_id}/detail")).json()["task"]
        assert detail["status"] == "resolved" and not detail["accepted_awaiting_merge"]
    stored = await db.get(Task, task_id)
    assert stored.status == "resolved" and stored.accepted_at is None
    assert (await db.get(TaskMergeApproval, approval_id)).state == "pending"
    assert await _counts(db, release_id) == (1, 0, 0)


@databases
async def test_an_operator_holds_only_with_the_override_and_a_written_reason(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory,
):
    db = db_session
    project, task, _, release_id, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    operator = Principal(kind="human", display_name="Release operator")
    db.add(operator)
    await db.flush()
    db.add(WorkspaceMembership(principal_id=operator.id, role="operator"))
    # The operator executed the work, so only an accountable override can accept it.
    (await db.get(Task, task.id)).executed_by_principal_id = operator.id
    await db.commit()
    await db.refresh(task)
    data, operator_id = TaskReviewWrite(**_accept(task)), operator.id

    async def hold(**authority):
        db.info["authority"] = Authority(operator_id, "human", workspace_role="operator", **authority)
        try:
            return await TaskBriefService(db).review_or_hold(task_id, data)
        finally:
            db.info.pop("authority", None)

    for authority, code in (({}, "independent_review_required"), ({"review_override": True}, "accountable_review_required")):
        with pytest.raises(AuthorityError) as refused:
            await hold(**authority)
        assert refused.value.code == code
        await db.rollback()
    assert await db.scalar(select(TaskMergeApproval.id).where(TaskMergeApproval.task_id == task_id)) is None

    reason = "Holding the export for its release merge"
    held, approval = await hold(review_override=True, reason=reason)
    await db.commit()
    assert held.status == "resolved"
    assert (approval.approver_kind, approval.override_reason, approval.principal_id) == ("operator", reason, operator_id)
    approval_id = approval.id
    recorded = (await db.scalars(select(TaskEvent.payload).where(
        TaskEvent.task_id == task_id, TaskEvent.event_type == "held_acceptance_recorded"))).one()
    assert reason in recorded and '"approver_kind": "operator"' in recorded

    await _merge(db, project)
    closed = await db.get(Task, task_id)
    assert closed.status == "closed" and closed.accepted_by_principal_id == operator_id
    reviews = (await db.scalars(select(TaskReviewRecord).where(TaskReviewRecord.task_id == task_id))).all()
    assert [(row.verdict, row.kind, row.principal_id) for row in reviews] == [("accept", "owner_override", operator_id)]
    assert (await db.get(TaskMergeApproval, approval_id)).state == "closed"
    # An operator's override accepts the work but is no independent review, which a release counts.
    assert closed.accepted_at is not None
    assert await _counts(db, release_id) == (1, 0, 1)


@databases
async def test_a_held_acceptance_that_no_longer_passes_review_stays_implemented(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        reviewed = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert reviewed.status_code == 200, reviewed.text
    # The project now requires an independent publisher, which no person can be.
    (await db.get(Project, project.id)).require_different_review_publisher = True
    await db.commit()
    await _merge(db, project)
    stored = await db.get(Task, task_id)
    assert stored.status == "resolved" and stored.accepted_at is None
    approval = await db.get(TaskMergeApproval, reviewed.json()["merge_approval"]["id"])
    assert approval.state == "pending"
    payload = (await db.scalars(select(TaskEvent.payload).where(
        TaskEvent.task_id == task_id, TaskEvent.event_type == "held_acceptance_close_refused"))).one()
    assert "verified_publisher_review_required" in payload


async def _operator_hold(db, task):
    """An operator who executed the work holds its acceptance with the override and a written reason."""
    operator = Principal(kind="human", display_name="Release operator")
    db.add(operator)
    await db.flush()
    db.add(WorkspaceMembership(principal_id=operator.id, role="operator"))
    (await db.get(Task, task.id)).executed_by_principal_id = operator.id
    await db.commit()
    await db.refresh(task)
    operator_id, task_id = operator.id, task.id
    db.info["authority"] = Authority(operator_id, "human", workspace_role="operator", review_override=True,
                                     reason="Holding the export for its release merge")
    try:
        _, approval = await TaskBriefService(db).review_or_hold(task_id, TaskReviewWrite(**_accept(task)))
    finally:
        db.info.pop("authority", None)
    await db.commit()
    return operator_id, approval.id


async def _refusal(db, task_id):
    return json.loads((await db.scalars(select(TaskEvent.payload).where(
        TaskEvent.task_id == task_id, TaskEvent.event_type == "held_acceptance_close_refused"))).one())


async def _still_held(db, task_id, approval_id):
    """Nothing of the close was written: the task is Implemented and the approval still pending."""
    stored = await db.get(Task, task_id)
    assert stored.status == "resolved" and stored.accepted_at is None and stored.accepted_by_principal_id is None
    assert (await db.get(TaskMergeApproval, approval_id)).state == "pending"
    assert (await db.scalars(select(TaskReviewRecord.id).where(TaskReviewRecord.task_id == task_id))).all() == []
    assert "held_acceptance_closed" not in await _event_types(db, task_id)


@databases
async def test_an_approver_who_lost_the_role_before_the_merge_cannot_close_it(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    operator_id, approval_id = await _operator_hold(db, task)
    # Between the hold and the merge the operator becomes a member, who cannot override a review.
    (await db.get(WorkspaceMembership, operator_id)).role = "member"
    await db.commit()

    response = await _merge(db, project)
    assert response.accepted
    await _still_held(db, task_id, approval_id)
    refusal = await _refusal(db, task_id)
    assert (refusal["approval_id"], refusal["approver_kind"], refusal["principal_id"]) == (
        approval_id, "operator", operator_id)
    # A member cannot accept work it executed.
    assert refusal["code"] == "independent_review_required"


@databases
async def test_an_unexpected_error_while_closing_writes_nothing_and_the_merge_still_succeeds(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    _, approval_id = await _operator_hold(db, task)
    change_status = TaskService.change_status

    async def close_then_fail(self, *args, **kwargs):
        # The status change is written first, so a rollback must take it back.
        await change_status(self, *args, **kwargs)
        await self.db.flush()
        raise RuntimeError("connection to secret-host:5432 lost")

    monkeypatch.setattr(TaskService, "change_status", close_then_fail)
    response = await _merge(db, project)
    assert response.accepted
    await _still_held(db, task_id, approval_id)
    refusal = await _refusal(db, task_id)
    assert refusal["code"] == "held_acceptance_close_failed" and "RuntimeError" in refusal["message"]
    assert "secret-host" not in json.dumps(refusal)

    # The next merge observation tries again and closes it once the error is gone.
    monkeypatch.setattr(TaskService, "change_status", change_status)
    assert (await _merge(db, project, delivery="redelivered")).accepted
    assert (await db.get(Task, task_id)).status == "closed"
    assert (await db.get(TaskMergeApproval, approval_id)).state == "closed"


@databases
async def test_dependants_treat_a_held_acceptance_as_accepted_only_once_the_merge_is_verified(
    db_session, db_session_factory, task_factory, actor_factory, profile_factory, monkeypatch,
):
    db = db_session
    project, task, _, _, _, _ = await _reviewed_delivery(db, task_factory, actor_factory, profile_factory)
    task_id = task.id
    dependant = await task_factory(project_id=project.id)
    dependant_id = dependant.id
    db.add(DeliveryDependency(task_id=dependant.id, prerequisite_task_id=task.id))
    await db.commit()
    async with _reviewer(db, db_session_factory, monkeypatch) as browser:
        reviewed = await browser.post(f"/api/tasks/{task.id}/review", json=_accept(task))
        assert reviewed.status_code == 200 and reviewed.json()["accepted_awaiting_merge"], reviewed.text
    (entry,) = await DeliveryDependencyService(db).projection(dependant_id)
    assert (entry["ready"], entry["accepted_awaiting_merge"], entry["reason"]) == (
        False, False, "prerequisite_acceptance_required")
    assert not await DeliveryDependencyService(db).ready(dependant_id)

    await _merge(db, project)
    assert (await db.get(Task, task_id)).status == "closed"
    (entry,) = await DeliveryDependencyService(db).projection(dependant_id)
    assert entry["ready"] and entry["reason"] is None
    assert await DeliveryDependencyService(db).ready(dependant_id)
