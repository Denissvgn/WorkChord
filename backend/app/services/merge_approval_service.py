"""Record, read and redeem an independent approval that waits for the delivery merge.

An independent pass on work whose delivery pull request is not verified as
merged keeps the task in Implemented. Its evidence is kept as a pending approval
of the exact submitted candidate: *accepted, awaiting merge*.

- An assigned agent verifier's approval: after WorkChord observes the merge of
  that candidate into the intended target, the same reviewer closes the task
  from the receipt. Work that depends on it may start before the merge.
- A person's approval (the independent reviewer) or an operator's (an
  accountable review override with its recorded reason): the task closes when
  WorkChord verifies the merge, under the approver's own current authority, and
  the closure is attributed to the approver. Work that depends on it treats it as
  accepted only once the merge is verified and the task closed.

Either closure records one accepted review on the exact delivery. A receipt is
stale once the task's sealed context (brief, evidence, artifact revision,
status, ...) or its latest submission changed after the approval: provider
observations of the pull request change neither. It is stale as well when the
approval or the submission names no single pull request and full commit: such a
delivery can never be confirmed as merged. A stale receipt never closes
anything.
"""

from __future__ import annotations

import copy
import dataclasses
import logging
from dataclasses import replace
from typing import Any, Optional

from sqlalchemy import select

from app.authority import AuthorityError, internal_authority
from app.commands import PlanningConflict, current_command
from app.models.task_merge_approval import TaskMergeApproval
from app.schemas.merge_approval import AgentMergeApprovalReceipt
from app.refusal_next_steps import next_step_for
from app.services.delivery_merge_gate import DELIVERY_UNIDENTIFIED, current_submission, identified_submission, merge_hold
from app.services.execution_planning_window import task_context
from app.utils.github_links import full_commit_sha, parse_github_url, pull_request_key
from app.utils.time import utc_now

logger = logging.getLogger(__name__)


async def stale_reasons(db, task, approval: TaskMergeApproval, *, submission=None) -> list[str]:
    """Why this approval can no longer close the task; empty while it still describes the current work.

    ``submission`` is the task's ``current_submission`` when a list read already holds it.
    """
    if approval.state != "pending":
        return []
    reasons = []
    if task.status != "resolved" or task.canceled_at is not None:
        reasons.append("task_not_implemented")
    if (task.brief_revision, task.artifact_revision) != (approval.brief_revision, approval.artifact_revision):
        reasons.append("evidence_changed")
    elif task_context(task) != approval.task_context_digest:
        reasons.append("task_context_changed")
    submitted_key, submitted_sha = submission if submission is not None else await current_submission(db, task.id)
    # The approval covers exactly the submitted pull request and commit; any other submission is new work.
    if (submitted_key, submitted_sha) != _approved_delivery(approval):
        reasons.append("submission_changed")
    # Two missing commits are no match: neither side says which merge would deliver the work.
    if not _identified(approval) or submitted_key is not None and submitted_sha is None:
        reasons.append(DELIVERY_UNIDENTIFIED)
    return reasons


def _approved_delivery(approval: TaskMergeApproval) -> tuple[Optional[str], Optional[str]]:
    return pull_request_key(approval.pr_url), full_commit_sha(approval.commit_sha)


def _identified(approval: TaskMergeApproval) -> bool:
    """Whether the approval names the pull request and the full commit it approved."""
    return None not in _approved_delivery(approval)


def _stale_next_step(task_id: int, reasons: list[str]) -> Optional[dict[str, Any]]:
    # Work that is no longer Implemented has nothing to resubmit for this approval.
    if DELIVERY_UNIDENTIFIED not in reasons or "task_not_implemented" in reasons:
        return None
    return next_step_for(DELIVERY_UNIDENTIFIED, task_id=task_id)


async def receipt(db, task, approval: TaskMergeApproval) -> AgentMergeApprovalReceipt:
    reasons = await stale_reasons(db, task, approval)
    hold = await merge_hold(db, task) if approval.state == "pending" and not reasons else None
    return AgentMergeApprovalReceipt(
        id=approval.id, task_id=approval.task_id, approver_kind=approval.approver_kind,
        assignment_id=approval.assignment_id, actor_id=approval.actor_id, principal_id=approval.principal_id,
        override_reason=approval.override_reason,
        state="stale" if reasons else approval.state, stale_reasons=reasons,
        next_step=_stale_next_step(approval.task_id, reasons),
        close_ready=approval.state == "pending" and not reasons and hold is None, merge_hold=hold,
        reviewed_task_version=approval.reviewed_task_version, brief_revision=approval.brief_revision,
        artifact_revision=approval.artifact_revision, run_id=approval.run_id,
        candidate_digest=approval.candidate_digest, commit_sha=approval.commit_sha, pr_url=approval.pr_url,
        hold_reason=approval.hold_reason, closed_task_version=approval.closed_task_version,
        created_at=approval.created_at, closed_at=approval.closed_at,
    )


async def latest_for_assignment(db, assignment_id: int, actor_id: int) -> Optional[TaskMergeApproval]:
    return await db.scalar(select(TaskMergeApproval).where(
        TaskMergeApproval.assignment_id == assignment_id, TaskMergeApproval.actor_id == actor_id,
    ).order_by(TaskMergeApproval.id.desc()).limit(1))


async def latest_for_task(db, task_id: int) -> Optional[TaskMergeApproval]:
    return await db.scalar(select(TaskMergeApproval).where(TaskMergeApproval.task_id == task_id)
                           .order_by(TaskMergeApproval.id.desc()).limit(1))


async def record_approval(db, *, task, assignment, actor, data, candidate, submitted_run, hold) -> TaskMergeApproval:
    """Keep a verified pass of the exact candidate without closing the task.

    Refused as ``delivery_unidentified`` when the submission names no single commit to wait for.
    """
    from app.services.identity_service import acting_principal_id

    candidate = candidate or {}
    # The approval names the delivery exactly as the merge check reads it: the newest submission's
    # pull request and commit.
    submission = await identified_submission(db, task)
    _, commit_sha = submission
    pr_url = (hold.get("pull_request") or candidate.get("pr_url")
              or (submitted_run.pr_url if submitted_run is not None else None))
    run_id = candidate.get("run_id") or (submitted_run.id if submitted_run is not None else None)
    # Only the same verifier can repeat its approval after a queue update.
    existing = await db.scalar(select(TaskMergeApproval).where(
        TaskMergeApproval.assignment_id == assignment.id, TaskMergeApproval.actor_id == actor.id,
        TaskMergeApproval.approver_kind == "agent",
        TaskMergeApproval.state == "pending",
        TaskMergeApproval.reviewed_task_version == data.expected_task_version,
        TaskMergeApproval.artifact_revision == task.artifact_revision,
    ).order_by(TaskMergeApproval.id.desc()).limit(1))
    if (existing is not None and existing.candidate_digest == candidate.get("digest")
            and _approved_delivery(existing) == submission):
        return existing
    try:
        pr_url = parse_github_url(pr_url).url if pr_url else None
    except Exception:  # noqa: BLE001 - an unparseable URL is stored as submitted
        pass
    approval = TaskMergeApproval(
        task_id=task.id, approver_kind="agent", assignment_id=assignment.id, actor_id=actor.id,
        principal_id=await acting_principal_id(db),
        reviewed_task_version=data.expected_task_version, brief_revision=task.brief_revision,
        artifact_revision=task.artifact_revision, task_context_digest=task_context(task), run_id=run_id,
        candidate_digest=candidate.get("digest"), commit_sha=commit_sha, pr_url=pr_url, hold_reason=hold["reason"],
        reason=data.reason, evidence=data.evidence, observed_model=data.observed_model,
        reviewed_packet_sha256=data.reviewed_packet_sha256, state="pending", created_at=utc_now(),
    )
    db.add(approval)
    await db.flush()
    return approval


HELD_ACCEPTANCE_KINDS = ("person", "operator")
EVIDENCE_TEXT = "review_evidence"


def start_eligible(approval: Optional[TaskMergeApproval]) -> bool:
    """Whether work that depends on the approved task may start before its merge: only on an agent verifier's."""
    return approval is not None and approval.approver_kind == "agent"


async def record_held_acceptance(db, *, task, data, hold, approver_kind: str,
                                 override_reason: Optional[str]) -> tuple[TaskMergeApproval, bool]:
    """Keep a person's or operator's accept of the exact submitted delivery without closing the task.

    The caller has run every acceptance check except the merge. The approval is attributed to the
    acting principal; work without an attributable person or operator is refused. Returns the
    approval and whether it is new: a repeated accept of the same delivery keeps the first.
    Refused as ``delivery_unidentified`` when the submission names no single commit to wait for.
    """
    from app.models.agent import AgentRun
    from app.services.identity_service import acting_principal_id

    if approver_kind not in HELD_ACCEPTANCE_KINDS:
        raise ValueError(f"Unknown approver kind {approver_kind}")
    principal_id = await acting_principal_id(db)
    if principal_id is None:
        raise AuthorityError("attributable_reviewer_required",
                             "Recording accepted, awaiting merge needs an attributable person or operator identity.")
    submission = await identified_submission(db, task)
    _, commit_sha = submission
    run = await db.scalar(select(AgentRun).where(AgentRun.task_id == task.id, AgentRun.status == "succeeded")
                          .order_by(AgentRun.id.desc()).limit(1))
    pr_url = hold.get("pull_request") or (run.pr_url if run is not None else None)
    # A repeated accept of the same delivery by the same approver keeps the first approval.
    latest = await latest_for_task(db, task.id)
    if (latest is not None and latest.state == "pending" and latest.approver_kind == approver_kind
            and latest.principal_id == principal_id and latest.reviewed_task_version == data.expected_version
            and latest.artifact_revision == task.artifact_revision and _approved_delivery(latest) == submission):
        return latest, False
    try:
        pr_url = parse_github_url(pr_url).url if pr_url else None
    except Exception:  # noqa: BLE001 - an unparseable URL is stored as submitted
        pass
    approval = TaskMergeApproval(
        task_id=task.id, approver_kind=approver_kind, assignment_id=None, actor_id=None, principal_id=principal_id,
        reviewed_task_version=data.expected_version, brief_revision=task.brief_revision,
        artifact_revision=task.artifact_revision, task_context_digest=task_context(task),
        run_id=run.id if run is not None else None, candidate_digest=None, commit_sha=commit_sha, pr_url=pr_url,
        hold_reason=hold["reason"], reason=data.reason, override_reason=override_reason,
        evidence={EVIDENCE_TEXT: data.evidence}, state="pending", created_at=utc_now(),
    )
    db.add(approval)
    await db.flush()
    return approval, True


def approval_assignment_identity(assignment) -> dict[str, Any]:
    """The assignment facts that identify the authorization at verdict time."""
    return {key: getattr(assignment, key) for key in (
        "id", "actor_id", "task_id", "purpose", "state", "reviewer_profile_id",
        "model_binding_id", "model_binding_revision", "review_selection",
    )}


def approval_authorization_digest(approval, assignment) -> str:
    from app.services.review_provenance import digest

    return digest({"approval_id": approval.id, "assignment": approval_assignment_identity(assignment)})


def approval_event(approval: TaskMergeApproval, hold: dict[str, Any], *, task_version: int, rationale: str) -> dict[str, Any]:
    return {
        "summary": "Independent approval recorded; the task stays Implemented until its delivery merge is verified",
        "approval_id": approval.id, "approver_kind": approval.approver_kind, "principal_id": approval.principal_id,
        "override_reason": approval.override_reason, "assignment_id": approval.assignment_id, "verdict": "pass",
        "reviewed_task_version": approval.reviewed_task_version, "brief_revision": approval.brief_revision,
        "artifact_revision": approval.artifact_revision, "reviewed_candidate_digest": approval.candidate_digest,
        "commit_sha": approval.commit_sha, "pr_url": approval.pr_url, "run_id": approval.run_id,
        "evidence": approval.evidence, "reason": approval.reason, "observed_model": approval.observed_model,
        "merge_hold": hold, "task_version": task_version, "rationale": rationale,
    }


class MergeApprovalStale(PlanningConflict):
    """A close refused because the approval no longer describes the work, with the next step when resubmitting is due."""

    def __init__(self, approval: TaskMergeApproval, reasons: list[str]):
        self.next_step = _stale_next_step(approval.task_id, reasons)
        codes = ", ".join(reasons)
        if self.next_step is not None:
            message = (f"This approval or the submission names no single pull request and full commit ({codes}), so no"
                       f" merge can close the task from it. {self.next_step['message']}")
        else:
            message = f"The task changed after this approval ({codes}); review the current submission again."
        super().__init__("merge_approval_stale", message)

    def detail(self):
        return {**super().detail(), **({"next_step": self.next_step} if self.next_step else {})}


def require_redeemable(approval: Optional[TaskMergeApproval], reasons: list[str]) -> TaskMergeApproval:
    if approval is None:
        raise PlanningConflict("merge_approval_not_found", "This review assignment has no merge approval of yours with that ID.")
    if approval.state == "closed":
        raise PlanningConflict("merge_approval_closed", "This approval already closed the task.")
    if reasons:
        raise MergeApprovalStale(approval, reasons)
    return approval


async def mark_closed_by_review(db, task) -> Optional[TaskMergeApproval]:
    """After an accepting review closed the task, mark that reviewer's pending held acceptance as redeemed."""
    from app.services.identity_service import acting_principal_id
    approval = await latest_for_task(db, task.id)
    if (approval is None or approval.state != "pending" or approval.approver_kind not in HELD_ACCEPTANCE_KINDS
            or task.status != "closed" or not _identified(approval) or approval.principal_id != await acting_principal_id(db, create=False)):
        return None
    approval.state, approval.closed_task_version, approval.closed_at = "closed", task.version, utc_now()
    return approval


async def _approver_authority(db, approval: TaskMergeApproval):
    """The approver's current authority, as its own request would carry it; None for a missing or disabled one."""
    from app.models.identity import LOCAL_PROFILE_ISSUER, IdentitySubject, Principal
    from app.services.identity_service import IdentityService
    with internal_authority(db):
        principal = await db.get(Principal, approval.principal_id) if approval.principal_id is not None else None
        if principal is None or not principal.enabled or principal.kind not in {"human", "system"}:
            return None
        authority = await IdentityService(db).context(principal, source="merge_approval")
        if authority.profile_id is None:
            # A trusted-local person is recorded under its profile's local principal.
            subject = await db.scalar(select(IdentitySubject.subject).where(
                IdentitySubject.principal_id == principal.id, IdentitySubject.issuer == LOCAL_PROFILE_ISSUER))
            if subject is not None and subject.isdigit():
                authority = replace(authority, profile_id=int(subject))
    operator = approval.approver_kind == "operator"
    return replace(authority, review_override=operator, reason=approval.override_reason if operator else None)


async def _refusal_event(db, task_id: int, task_version: int, approval: dict, code: str, message: str) -> None:
    from app.models.agent import TaskEvent
    from app.services.task_service import TaskService
    key = f"held-acceptance-close-refused:{approval['approval_id']}:{task_version}:{code}"
    if await db.scalar(select(TaskEvent.id).where(TaskEvent.idempotency_key == key)) is not None:
        return
    await TaskService(db).record_task_event(task_id, "held_acceptance_close_refused", {
        "summary": "The delivery merge is verified, but the held acceptance could not close the task: " + message,
        **approval, "code": code, "message": message,
    }, actor_type="system", idempotency_key=key)


class _CloseRefused(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def _command_snapshot(db):
    """The command's reservations and deferred work, so a rolled-back close gives back what it took."""
    state = current_command(db)
    fields = {field.name: copy.copy(getattr(state, field.name)) for field in dataclasses.fields(state)} if state else {}
    info = {key: copy.copy(value) if isinstance(value, (dict, list, set)) else value
            for key, value in db.info.items() if key != "command"}
    return fields, info


def _restore_command(db, snapshot) -> None:
    fields, info = snapshot
    state = current_command(db)
    for name, value in fields.items():
        setattr(state, name, value)
    for key in [key for key in db.info if key != "command" and key not in info]:
        del db.info[key]
    db.info.update(info)


async def close_on_verified_merge(db, task_id: int) -> Optional[TaskMergeApproval]:
    """Close Implemented work from a person's or operator's held acceptance once its merge is verified.

    The caller holds the task's context lock. Nothing happens unless the task's newest approval is a
    person's or operator's pending approval that still describes the work and the merge of exactly that
    delivery is verified. Acceptance is then checked again under the approver's own current authority,
    with no deferral, and the close runs in a savepoint. A refusal (a lost role, a prerequisite still
    open, a policy now on, ...) or an unexpected error leaves the task Implemented and the approval
    pending with nothing written, and is recorded on the task once. It never fails the merge observation.
    """
    from app.models.task import Task
    from app.services.accepted_prerequisites import PrerequisitesNotClosed
    from app.services.task_brief_service import TaskBriefService
    from app.services.task_service import TaskService

    task = await db.get(Task, task_id, populate_existing=True)
    if task is None or task.status != "resolved" or task.canceled_at is not None or task.is_summary:
        return None
    approval = await latest_for_task(db, task.id)
    if approval is None or approval.approver_kind not in HELD_ACCEPTANCE_KINDS or approval.state != "pending":
        return None
    if await stale_reasons(db, task, approval) or await merge_hold(db, task) is not None:
        return None
    # A rolled-back savepoint expires what it changed; the refusal is recorded from these values.
    task_version = task.version
    approver = {"approval_id": approval.id, "approver_kind": approval.approver_kind,
                "principal_id": approval.principal_id}
    snapshot = _command_snapshot(db)
    refusal = None
    try:
        async with db.begin_nested():
            authority = await _approver_authority(db, approval)
            if authority is None:
                raise _CloseRefused("approver_unavailable", "The approver's identity is missing or disabled.")
            previous = db.info.get("authority")
            db.info["authority"] = authority
            try:
                # The same checks the closing review runs, here without deferral so a refusal changes nothing.
                await TaskBriefService(db).require_review(task, accepting=True)
                evidence = approval.evidence.get(EVIDENCE_TEXT, "") if isinstance(approval.evidence, dict) else ""
                closed, _, _ = await TaskService(db).change_status(
                    task.id, "closed", reason=approval.reason or "Accepted; the delivery merge is verified",
                    # The caller holds the task's context lock; the merge observation may have advanced its version.
                    review_evidence=evidence, expected_version=None, commit=False,
                )
                approval.state, approval.closed_task_version, approval.closed_at = "closed", closed.version, utc_now()
                await TaskService(db).record_task_event(task.id, "held_acceptance_closed", {
                    "summary": "The delivery merge is verified; the task closed from the held acceptance",
                    **approver, "override_reason": approval.override_reason,
                    "merged_commit_sha": approval.commit_sha, "pr_url": approval.pr_url, "task_version": closed.version,
                })
                # The closure is written and audited under the approver's authority.
                await db.flush()
            finally:
                db.info["authority"] = previous
    except (_CloseRefused, AuthorityError, PlanningConflict, PrerequisitesNotClosed, ValueError) as exc:
        refusal = (getattr(exc, "code", None) or "review_refused", str(exc))
    except Exception as exc:  # noqa: BLE001 - the merge observation must never fail on a held acceptance
        logger.exception("Closing task %s from held acceptance %s failed", task_id, approver["approval_id"])
        # Only the error's type: its text may carry internal detail.
        refusal = ("held_acceptance_close_failed",
                   f"Closing the task failed unexpectedly ({type(exc).__name__}); nothing was changed.")
    if refusal is not None:
        _restore_command(db, snapshot)
        await _refusal_event(db, task_id, task_version, approver, *refusal)
        return None
    return approval
