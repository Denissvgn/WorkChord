"""One operator disposition for a specific task and unchanged weekly drift.

This is advice for the supervising PM. It cannot grant an assignment, change
the checkpoint count, or relax admission, scheduling or execution policy.
"""
import hashlib
import json
from datetime import datetime

from sqlalchemy import select

from app.authority import AuthorityError
from app.commands import PlanningConflict, atomic_command, commit_or_flush, lock_planning
from app.http_authority import require_workspace_admin_authority
from app.models.agent import TaskEvent
from app.models.task import Task
from app.schemas.iteration import QuotaReview, QuotaReviewDecision
from app.services.supplier_quota_service import STALE_AFTER
from app.services.task_service import TaskService
from app.utils.time import as_utc, utc_now

REVIEW = "planning.quota_review"


def review_snapshot(summary, now, weights=None):
    """Offer review only for a single drift warning counted again at Review."""
    if (summary.closure.closed_on is not None or not summary.has_schedule
            or summary.risk_count != 1 or len(summary.supplier_quota_issues) != 1
            or summary.checkpoints_total != 6 or summary.checkpoints_done != 4
            or summary.inverted_dependencies):
        return None
    issue = summary.supplier_quota_issues[0]
    if (issue.code != "supplier_quota_drift" or issue.window_key != "weekly"
            or issue.observed_at is None or issue.observation_revision is None
            or issue.observation_stale or not issue.tasks_at_risk or not issue.instance_resets_at
            or not issue.available_units or issue.available_units <= 0):
        return None
    warnings = {item.id: (item.state, item.reason_codes)
                for item in summary.checkpoints if item.state != "done"}
    if warnings != {"team": ("warn", ["supplier_quota_drift"]), "review": ("warn", ["risks_to_acknowledge"])}:
        return None
    reset = as_utc(datetime.fromisoformat(issue.instance_resets_at))
    observed = as_utc(issue.observed_at)
    if not observed <= now < min(reset, observed + STALE_AFTER):
        return None
    at_risk = sorted(row.task_id for row in issue.tasks_at_risk)
    rates = []
    for row in summary.quota_utilization:
        pair = row.account_id, row.catalog_entry_id
        weight = (weights or {}).get(pair, row.weight_per_hour)
        if row.status != "available" or not weight or row.unknown_effort_task_count:
            return None
        rates.append((*pair, row.configured_model_alias, str(weight), str(row.target_percent),
                      str(row.utilization_percent), row.target_revision, str(row.planned_hours),
                      row.team_member_ids, row.binding_window))
    if not rates:
        return None
    rates.sort()
    inputs = [summary.iteration_id, summary.closure.revision, issue.account_id, issue.window_key,
              reset.isoformat(), observed.isoformat(), issue.observation_revision, issue.planned_units,
              issue.available_units, rates, at_risk]
    digest = hashlib.sha256(json.dumps(inputs, separators=(",", ":")).encode()).hexdigest()
    return QuotaReview(digest=digest, at_risk_task_ids=at_risk, observed_at=observed,
                       expires_at=min(reset, observed + STALE_AFTER))


def _decision_digest(plan: str, event_id: int) -> str:
    """A form opened before another operator decision cannot replace that decision."""
    return hashlib.sha256(f"{plan}:{event_id}".encode()).hexdigest()


async def _plan_digest(db, iteration_id, snapshot):
    # Equal aggregate hours can hide a change to the work or its sequencing.
    rows = await db.execute(select(Task.id, Task.version, Task.status, Task.assignee_id, Task.start_date,
                                   Task.end_date, Task.is_deferred).where(
        Task.iteration_id == iteration_id).order_by(Task.id))
    scope = json.dumps([snapshot, [tuple(row) for row in rows]], default=str, separators=(",", ":"))
    return hashlib.sha256(scope.encode()).hexdigest()


async def current_review(db, summary, weights=None):
    now = as_utc(utc_now())
    review = review_snapshot(summary, now, weights)
    if not review:
        return None
    plan = await _plan_digest(db, summary.iteration_id, review.digest)
    row = (await db.execute(
        select(TaskEvent.id.label("event_id"), TaskEvent.payload, Task.id, Task.version)
        .join(Task, Task.id == TaskEvent.task_id)
        .where(Task.iteration_id == summary.iteration_id, TaskEvent.event_type == REVIEW,
               TaskEvent.actor_type == "user", TaskEvent.actor_id.is_(None))
        .order_by(TaskEvent.id.desc()).limit(1)
    )).first()
    review.digest = _decision_digest(plan, row.event_id if row else 0)
    if row:
        try:
            decision = json.loads(row.payload)
        except (ValueError, TypeError):
            return review
        if (isinstance(decision, dict) and decision.get("decision") == "allow"
                and decision.get("iteration_id") == summary.iteration_id
                and decision.get("task_id") == row.id and decision.get("plan") == plan
                and decision.get("task_version") == row.version and row.id not in review.at_risk_task_ids):
            review.allowed_task_id = row.id
            review.allowed_task_version = row.version
    return review


class QuotaReviewService:
    def __init__(self, db):
        self.db = db

    @atomic_command
    async def record(self, iteration_id: int, data: QuotaReviewDecision) -> QuotaReview:
        from app.services.iteration_service import IterationService

        authority = require_workspace_admin_authority(self.db.info.get("authority"))
        if authority.kind != "human":
            raise AuthorityError("operator_required", "A signed-in operator must review quota drift.")
        await lock_planning(self.db)
        task = await self.db.scalar(select(Task).where(
            Task.id == data.task_id, Task.iteration_id == iteration_id).with_for_update())
        if (not task or task.version != data.task_version or task.status not in {"active", "planned"}
                or task.is_deferred or task.canceled_at or task.claimed_by or task.blocked_reason):
            raise PlanningConflict("quota_review_stale", "Refresh the task and plan before reviewing quota.")
        summary = await IterationService(self.db).get_planning_readiness_summary(iteration_id)
        review = summary.quota_review if summary else None
        if not review or data.digest != review.digest or task.id in review.at_risk_task_ids:
            raise PlanningConflict("quota_review_stale", "Only an unaffected task in the current plan can proceed.")
        if (data.decision == "allow" and review.allowed_task_id is not None
                or data.decision == "hold" and review.allowed_task_id != task.id):
            raise PlanningConflict("quota_review_stale", "Refresh the current review before changing it.")
        tasks = TaskService(self.db)
        if data.decision == "allow":
            current = await tasks.get_by_id(task.id)
            view = tasks.task_to_response(current) if current else None
            if (not view or view.agent_working or view.effective_is_deferred
                    or not any(task.assignee_id in row.team_member_ids for row in summary.quota_utilization)
                    or task.status == "active" and not view.retained_work
                    or task.status == "planned" and not view.agent_readiness.start_ready):
                raise PlanningConflict("quota_review_stale", "Select an idle, ready task or a retained handoff.")
        snapshot = review_snapshot(summary, as_utc(utc_now()))
        if not snapshot:
            raise PlanningConflict("quota_review_stale", "The quota observation expired during review.")
        plan = await _plan_digest(self.db, iteration_id, snapshot.digest)
        event = await tasks.record_task_event(task.id, REVIEW, {
            "plan": plan,
            **data.model_dump(), "iteration_id": iteration_id, "expires_at": review.expires_at.isoformat(),
            "at_risk_task_ids": review.at_risk_task_ids,
        })
        await self.db.flush()
        review.digest = _decision_digest(plan, event.id)
        await commit_or_flush(self.db)
        review.allowed_task_id = task.id if data.decision == "allow" else None
        review.allowed_task_version = task.version if data.decision == "allow" else None
        return review
