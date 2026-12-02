"""Record, read and redeem an independent approval that waits for the delivery merge.

An assigned verifier's pass on work whose delivery pull request is not verified
as merged keeps the task in Implemented. Its evidence is kept as a pending
approval of the exact submitted candidate. After WorkChord observes the merge of
that candidate into the intended target, the same reviewer closes the task from
the receipt; the closure records one accepted review on the exact delivery.

A receipt never closes anything by itself, and a merge never closes anything by
itself. A receipt is stale once the task's sealed context (brief, evidence,
artifact revision, status, ...) or its latest submission changed after the
approval: provider observations of the pull request change neither.
"""

from __future__ import annotations

from typing import Any, Optional

from sqlalchemy import select

from app.commands import PlanningConflict
from app.models.task_merge_approval import TaskMergeApproval
from app.schemas.agent import AgentMergeApprovalReceipt
from app.services.delivery_merge_gate import current_submission, merge_hold
from app.services.execution_planning_window import task_context
from app.utils.github_links import parse_github_url, pull_request_key
from app.utils.time import utc_now


async def stale_reasons(db, task, approval: TaskMergeApproval) -> list[str]:
    """Why this approval can no longer close the task; empty while it still describes the current work."""
    if approval.state != "pending":
        return []
    reasons = []
    if task.status != "resolved" or task.canceled_at is not None:
        reasons.append("task_not_implemented")
    if (task.brief_revision, task.artifact_revision) != (approval.brief_revision, approval.artifact_revision):
        reasons.append("evidence_changed")
    elif task_context(task) != approval.task_context_digest:
        reasons.append("task_context_changed")
    submitted_key, submitted_sha = await current_submission(db, task.id)
    # The approval covers exactly the submitted pull request and commit; any other submission is new work.
    if (submitted_key, submitted_sha) != (pull_request_key(approval.pr_url), approval.commit_sha):
        reasons.append("submission_changed")
    return reasons


async def receipt(db, task, approval: TaskMergeApproval) -> AgentMergeApprovalReceipt:
    reasons = await stale_reasons(db, task, approval)
    hold = await merge_hold(db, task) if approval.state == "pending" and not reasons else None
    return AgentMergeApprovalReceipt(
        id=approval.id, task_id=approval.task_id, assignment_id=approval.assignment_id, actor_id=approval.actor_id,
        state="stale" if reasons else approval.state, stale_reasons=reasons,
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
    """Keep a verified pass of the exact candidate without closing the task."""
    from app.services.identity_service import acting_principal_id

    candidate = candidate or {}
    # The approval names the delivery exactly as the merge check reads it: the newest submission's
    # pull request and commit (None when the submission names no commit, which the check holds).
    _, commit_sha = await current_submission(db, task.id)
    pr_url = (hold.get("pull_request") or candidate.get("pr_url")
              or (submitted_run.pr_url if submitted_run is not None else None))
    run_id = candidate.get("run_id") or (submitted_run.id if submitted_run is not None else None)
    # A repeated pass for the same candidate keeps the first approval.
    existing = await db.scalar(select(TaskMergeApproval).where(
        TaskMergeApproval.assignment_id == assignment.id, TaskMergeApproval.state == "pending",
        TaskMergeApproval.reviewed_task_version == data.expected_task_version,
        TaskMergeApproval.artifact_revision == task.artifact_revision,
    ).order_by(TaskMergeApproval.id.desc()).limit(1))
    if existing is not None and existing.candidate_digest == candidate.get("digest") and existing.commit_sha == commit_sha:
        return existing
    try:
        pr_url = parse_github_url(pr_url).url if pr_url else None
    except Exception:  # noqa: BLE001 - an unparseable URL is stored as submitted
        pass
    approval = TaskMergeApproval(
        task_id=task.id, assignment_id=assignment.id, actor_id=actor.id, principal_id=await acting_principal_id(db),
        reviewed_task_version=data.expected_task_version, brief_revision=task.brief_revision,
        artifact_revision=task.artifact_revision, task_context_digest=task_context(task), run_id=run_id,
        candidate_digest=candidate.get("digest"), commit_sha=commit_sha, pr_url=pr_url, hold_reason=hold["reason"],
        reason=data.reason, evidence=data.evidence, observed_model=data.observed_model,
        reviewed_packet_sha256=data.reviewed_packet_sha256, state="pending", created_at=utc_now(),
    )
    db.add(approval)
    await db.flush()
    return approval


def approval_event(approval: TaskMergeApproval, hold: dict[str, Any], *, task_version: int, rationale: str) -> dict[str, Any]:
    return {
        "summary": "Independent approval recorded; the task stays Implemented until its delivery merge is verified",
        "approval_id": approval.id, "assignment_id": approval.assignment_id, "verdict": "pass",
        "reviewed_task_version": approval.reviewed_task_version, "brief_revision": approval.brief_revision,
        "artifact_revision": approval.artifact_revision, "reviewed_candidate_digest": approval.candidate_digest,
        "commit_sha": approval.commit_sha, "pr_url": approval.pr_url, "run_id": approval.run_id,
        "evidence": approval.evidence, "reason": approval.reason, "observed_model": approval.observed_model,
        "merge_hold": hold, "task_version": task_version, "rationale": rationale,
    }


def require_redeemable(approval: Optional[TaskMergeApproval], reasons: list[str]) -> TaskMergeApproval:
    if approval is None:
        raise PlanningConflict("merge_approval_not_found", "This review assignment has no merge approval of yours with that ID.")
    if approval.state == "closed":
        raise PlanningConflict("merge_approval_closed", "This approval already closed the task.")
    if reasons:
        raise PlanningConflict(
            "merge_approval_stale",
            "The task changed after this approval (" + ", ".join(reasons) + "); review the current submission again.",
        )
    return approval
