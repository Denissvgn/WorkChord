"""Task status transitions, roll-up reconciliation, and status reporting."""

from app.authority import AuthorityError, internal_authority
from app.commands import atomic_command, command_transaction, commit_or_flush, current_command, lock_iterations

import json
from collections import deque
from contextlib import nullcontext
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any, Optional, Sequence, TYPE_CHECKING

from sqlalchemy import and_, case, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, selectinload

from app.models.iteration import Iteration
from app.models.task import Task, TaskDependency, TaskStatus
from app.models.task_status_log import TaskStatusLog
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.services.language_service import (
    automatic_child_status_reason,
    backlog_schedule_message,
    closed_iteration_next_step,
    closed_iteration_schedule_message,
    incomplete_dependency_message,
    resolve_runtime_ui_language,
    schedule_next_step_message,
)
from app.services.outbound_webhook_service import OutboundWebhookService
from app.services.work_metrics import effectively_deferred_ids

if TYPE_CHECKING:
    from app.services.task_service import TaskService


CLOSE_NEEDS_REVIEW_MESSAGE = ("Closing records acceptance and needs review evidence. Accept the work with "
                              "POST /api/tasks/{task_id}/review, giving the brief revision, artifact revision, reason and evidence.")


def require_agent_protocol(db: AsyncSession) -> None:
    authority = db.info.get("authority")
    if authority is not None and authority.kind == "agent" and authority.source == "rest":
        raise AuthorityError("agent_protocol_required", "Use the assigned-work command with its current execution fence.")


def require_workable(task: Task) -> None:
    if task.canceled_at or task.blocked_reason:
        raise ValueError("Canceled or blocked work cannot change lifecycle")
    if task.status == TaskStatus.POSTPONED.value:
        raise ValueError("Postponed work cannot change lifecycle; reactivate it first")


def require_leaf(task: Task) -> None:
    if task.is_summary or task.children:
        raise ValueError("Summary lifecycle is derived from its leaf work")


def require_not_deferred(task: Task) -> None:
    from app.commands import PlanningConflict
    from app.services.work_metrics import effective_work_flags
    if effective_work_flags(task)["effective_is_deferred"]:
        raise PlanningConflict("task_deferred", "Remove deferral before executing work.")


async def require_start_gates(db: AsyncSession, task: Task) -> None:
    """Refuse a start while a delivery prerequisite or an owner's approval is missing."""
    from app.services.delivery_dependency_service import DeliveryDependencyService
    if not await DeliveryDependencyService(db).ready(task.id):
        raise ValueError("Delivery prerequisites must be accepted before starting this work")
    from app.services.task_approval_service import require_approval_gates
    await require_approval_gates(db, task.id)


async def require_start_checks(db: AsyncSession, task: Task) -> None:
    """The refusals a start meets before the one for missing dates, in the order ``change_status`` meets them.

    For a caller that answers for missing dates itself. Versions are the caller's own concern.
    """
    from app.authority import require_project
    require_agent_protocol(db)
    require_workable(task)
    require_leaf(task)
    require_not_deferred(task)
    require_project(db, task.project_id, "execute")
    await require_start_gates(db, task)


class TaskStatusService:
    """Own status transitions, dependent cascades, and parent reconciliation."""

    VALID_TRANSITIONS = {
        TaskStatus.PLANNED.value: {TaskStatus.ACTIVE.value},
        TaskStatus.ACTIVE.value: {TaskStatus.RESOLVED.value},
        TaskStatus.RESOLVED.value: {TaskStatus.ACTIVE.value, TaskStatus.CLOSED.value},
        TaskStatus.CLOSED.value: set(),
        # Postponed work moves only through the postpone and reactivate commands.
        TaskStatus.POSTPONED.value: set(),
    }
    # The only moves into and out of postponed; TaskPostponementService owns them.
    POSTPONEMENT_TRANSITIONS = {
        TaskStatus.PLANNED.value: {TaskStatus.POSTPONED.value},
        TaskStatus.ACTIVE.value: {TaskStatus.POSTPONED.value},
        TaskStatus.RESOLVED.value: {TaskStatus.POSTPONED.value},
        TaskStatus.POSTPONED.value: {TaskStatus.PLANNED.value, TaskStatus.RESOLVED.value},
    }
    ROLLUP_TRANSITIONS = {
        status.value: {
            target.value for target in TaskStatus if target.value != status.value
        }
        for status in TaskStatus
    }

    def __init__(self, db: AsyncSession, task_service: "TaskService"):
        self.db = db
        self.task_service = task_service

    @staticmethod
    def derive_parent_status(child_statuses: Sequence[str]) -> str:
        """Derive the complete parent roll-up truth table from child statuses."""
        statuses = list(child_statuses)
        if not statuses:
            raise ValueError("Parent status requires at least one child status.")
        if all(status == TaskStatus.POSTPONED.value for status in statuses):
            return TaskStatus.POSTPONED.value
        # Beside other work, a postponed leaf is neither started nor done.
        statuses = [TaskStatus.PLANNED.value if status == TaskStatus.POSTPONED.value else status
                    for status in statuses]
        if all(status == TaskStatus.PLANNED.value for status in statuses):
            return TaskStatus.PLANNED.value
        if all(status == TaskStatus.CLOSED.value for status in statuses):
            return TaskStatus.CLOSED.value
        if all(
            status in {TaskStatus.RESOLVED.value, TaskStatus.CLOSED.value}
            for status in statuses
        ):
            return TaskStatus.RESOLVED.value
        return TaskStatus.ACTIVE.value

    @atomic_command
    async def change_status(
        self,
        task_id: int,
        new_status: TaskStatus | str,
        reason: Optional[str] = None,
        actor_type: str = "user",
        actor_id: Optional[int] = None,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        expected_version: Optional[int] = None,
        commit: bool = True,
        reserve_version: bool = True,
        manual_execution: bool = False,
        review_evidence: str | None = None,
        review_rework: bool = False,
    ) -> tuple[Optional[Task], list[dict], bool]:
        """Apply one valid direct transition and reconcile its ancestor chain."""
        authority = self.db.info.get("authority")
        if authority is not None and authority.kind == "agent":
            if (new_status.value if hasattr(new_status, "value") else str(new_status)) == "closed" and authority.actor_role != "verifier":
                raise AuthorityError("independent_review_required", "Execution cannot accept its own work.")
            require_agent_protocol(self.db)
        from app.commands import PlanningConflict
        from app.services.task_hierarchy_service import TaskTreeIntegrityError
        try:
            await self.task_service._lock_task_scope(task_id)
            task = await self.task_service.get_by_id(task_id)
        except TaskTreeIntegrityError as exc:
            raise PlanningConflict("task_ancestry_invalid", "Reload or repair this task's ancestry before executing work.") from exc
        if task is None:
            return None, [], False
        require_workable(task)
        if manual_execution and authority is not None and authority.kind not in {"human", "local"}:
            raise AuthorityError("human_execution_required", "Manual execution requires a human identity.")
        require_leaf(task)
        self.task_service.ensure_expected_version(task, expected_version)

        new_status_value = (
            new_status.value if hasattr(new_status, "value") else str(new_status)
        )
        if new_status_value == TaskStatus.POSTPONED.value:
            raise ValueError("Postpone work with the postpone command, which records a reason and reactivation requirements")
        if new_status_value in {"active", "resolved"} and not review_rework:
            require_not_deferred(task)
        from app.authority import require_project
        command = current_command(self.db)
        evidence_return = (authority is not None and command is not None and task.status == "resolved" and
                           new_status_value == "active" and (authority.actor_id, task.id) in command.evidence_returns)
        require_project(self.db, task.project_id, "manage" if evidence_return else
                        "review" if new_status_value == "closed" or review_rework else "execute")
        if review_rework:
            if task.status != "resolved" or new_status_value != "active":
                raise ValueError("Review rework requires a resolved-to-active transition")
            self.db.info.setdefault("review_rework_tasks", set()).add(task.id)
        if new_status_value not in self.VALID_TRANSITIONS.get(task.status, set()):
            return None, [], False

        if new_status_value == "closed" and review_evidence is None:
            # Closing is accepting: only a review, an assigned verdict or an owner override
            # carries the evidence an acceptance record needs, so a plain close is refused.
            raise ValueError(CLOSE_NEEDS_REVIEW_MESSAGE)
        if new_status_value == "closed":
            from app.services.task_brief_service import TaskBriefService
            await TaskBriefService(self.db).require_review(task, accepting=True, defer_prerequisites=True)
        ui_language = await resolve_runtime_ui_language(self.db)
        if task.status == TaskStatus.PLANNED.value:
            await require_start_gates(self.db, task)
            if not manual_execution and (not task.start_date or not task.end_date):
                raise ValueError(await schedule_refusal(self.db, task, ui_language))
            for dependency in task.dependencies:
                dependency_task = await self.task_service.get_by_id(
                    dependency.depends_on_id
                )
                if dependency_task and (dependency_task.canceled_at or dependency_task.status not in {
                    TaskStatus.RESOLVED.value,
                    TaskStatus.CLOSED.value,
                }):
                    from app.services.task_root_blocker_service import TaskRootBlockerService, root_blocker_suffix
                    message = incomplete_dependency_message(
                        dependency_task.title,
                        dependency_task.status,
                        ui_language,
                    )
                    root = await TaskRootBlockerService(self.db).root_blocker(task.id, language=ui_language)
                    raise ValueError(message + (root_blocker_suffix(root, ui_language) if root else ""))
        start_record = None
        if task.status == TaskStatus.PLANNED.value and new_status_value == TaskStatus.ACTIVE.value:
            from app.services.accepted_prerequisites import accepted_unmerged
            start_record = await accepted_unmerged(self.db, task)

        from app.services.snapshot_service import SnapshotService
        await SnapshotService(self.db).create_snapshot(task.iteration_id, "before_status_change")
        reviewed_version = task.version
        accepting = new_status_value == "closed" and review_evidence is not None
        updated, cascade_updates, notification_sent = await self._apply_transition(
            task,
            new_status_value,
            reason=reason,
            actor_type=actor_type,
            actor_id=actor_id,
            trace_id=trace_id,
            span_id=span_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
            expected_version=expected_version,
            automatic=False,
            reserve_version=reserve_version,
            accepting=accepting,
        )
        if start_record is not None:
            from app.services.accepted_prerequisites import record_start
            await record_start(self.db, self.task_service, updated, start_record)
        if accepting or review_rework:
            from app.services.task_brief_service import TaskBriefService
            await TaskBriefService(self.db).record_review(
                updated, reviewed_task_version=reviewed_version, verdict="accept" if accepting else "reject",
                reason=reason, evidence=review_evidence,
            )
        if updated.parent_id is not None:
            await self.reconcile_parent_chain(
                updated.parent_id,
                visited={updated.id},
                commit=False,
            )
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        refreshed = await self.task_service.get_by_id(task_id)
        return refreshed, cascade_updates, notification_sent

    async def _apply_transition(
        self,
        task: Task,
        new_status: str,
        *,
        reason: Optional[str],
        actor_type: str,
        actor_id: Optional[int] = None,
        trace_id: Optional[str] = None,
        span_id: Optional[str] = None,
        correlation_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        expected_version: Optional[int],
        automatic: bool,
        reserve_version: bool = True,
        postponement: bool = False,
        accepting: bool = False,
    ) -> tuple[Task, list[dict], bool]:
        """Run the shared mutation, audit, delivery, and notification semantics."""
        old_status = task.status
        if old_status == new_status:
            return task, [], False
        transition_map = (self.ROLLUP_TRANSITIONS if automatic else
                          self.POSTPONEMENT_TRANSITIONS if postponement else self.VALID_TRANSITIONS)
        if new_status not in transition_map.get(old_status, set()):
            raise ValueError(f"Invalid task status transition: {old_status} -> {new_status}")

        from app.services.work_metrics import working_today
        from app.models.project import Project
        from app.utils.time import utc_now
        from app.models.calendar import Calendar
        timezone = (await self.db.scalar(select(Project.timezone).where(Project.id == task.project_id)) if task.project_id else
                    await self.db.scalar(select(Calendar.timezone).join(Iteration, Iteration.calendar_id == Calendar.id).where(Iteration.id == task.iteration_id)))
        today, now = working_today(timezone), utc_now()
        original_end_date = task.end_date
        from app.services.identity_service import acting_principal_id
        principal_id = None
        if not automatic and not postponement and (new_status in {"active", "resolved"} or accepting):
            principal_id = await acting_principal_id(self.db)
        if automatic:
            self.db.info.setdefault("derived_rollups", set()).add(task.id)
            task.is_summary = True
        elif postponement:
            # Stopping and resuming keep the brief, progress, evidence, dates and
            # execution provenance exactly as they were.
            pass
        elif new_status == TaskStatus.ACTIVE.value:
            task.progress = None
            task.started_at = task.started_at or now
            task.actual_start_date = task.actual_start_date or today
            task.resolved_at = task.accepted_at = task.accepted_by_principal_id = task.accepted_version = None
            task.actual_end_date = None
            if old_status == TaskStatus.PLANNED.value and task.execution_mode != "manual":
                # The forecast follows the actual start, earlier or later, and keeps its length.
                if task.start_date and today != task.start_date and task.end_date:
                    task.end_date += timedelta(days=(today - task.start_date).days)
                task.start_date = today
            if task.id not in self.db.info.get("review_rework_tasks", set()):
                task.executed_by_principal_id = principal_id
        elif new_status == TaskStatus.RESOLVED.value:
            task.resolved_at = now
            if task.execution_mode != "manual" and task.start_date and task.end_date and task.end_date != today:
                # The forecast ends when the work was really submitted, so its assignee is free from then.
                task.end_date = max(task.start_date, today)
            # A provider confirms delivery and has no role in executing the work.
            if actor_type != "github":
                task.executed_by_principal_id = principal_id or task.executed_by_principal_id
            task.accepted_at = task.accepted_by_principal_id = task.accepted_version = None
        elif new_status == TaskStatus.CLOSED.value:
            task.actual_end_date = today
            task.accepted_at = now if accepting else None
            task.accepted_by_principal_id = principal_id
            task.accepted_version = None

        task.status = new_status
        if reserve_version:
            await self.task_service.reserve_task_version(task, expected_version)
        if accepting:
            task.accepted_version = task.version

        cascade_updates: list[dict] = []
        status_log = TaskStatusLog(
            task_id=task.id,
            from_status=old_status,
            to_status=new_status,
            reason=reason,
            triggered_by=actor_type,
        )
        self.db.add(status_log)
        if (
            not automatic
            and original_end_date
            and task.end_date
            and task.end_date != original_end_date
        ):
            # The caller's own change is authorized as the caller. Moving the dates of
            # the work behind it follows from that change, so the server does it itself;
            # a worker has no planning scope and could otherwise never start late work.
            from app.authority import internal_authority
            await self.db.flush()
            with internal_authority(self.db):
                cascade_updates = await self.cascade_update_dependents(
                    task,
                    original_end_date,
                    reason=f"Predecessor task '{task.title}' dates updated",
                )
                await self.db.flush()
            status_log.affected_task_ids = json.dumps(
                [item["task_id"] for item in cascade_updates]
            )

        await self.task_service.record_task_event(
            task.id,
            "status_changed",
            {
                "from_status": old_status,
                "to_status": new_status,
                "reason": reason,
                "affected_task_ids": [item["task_id"] for item in cascade_updates],
                "version": task.version,
            },
            actor_type=actor_type,
            actor_id=actor_id,
            trace_id=trace_id,
            span_id=span_id,
            correlation_id=correlation_id,
            idempotency_key=idempotency_key,
        )
        result = await self.db.execute(
            select(Iteration).where(Iteration.id == task.iteration_id)
        )
        iteration = result.scalar_one_or_none()
        event_data = {
            "task_id": task.id,
            "iteration_id": task.iteration_id,
            "project_id": task.project_id,
            "from_status": old_status,
            "to_status": new_status,
            "reason": reason,
            "affected_task_ids": [item["task_id"] for item in cascade_updates],
            "version": task.version,
            "automatic": automatic,
        }
        await OutboundWebhookService(self.db).enqueue_status_change(
            event_type="task.status_changed",
            entity_type="task",
            entity_id=task.id,
            data=event_data,
            email_payload={
                "task_title": task.title,
                "task_id": task.id,
                "old_status": old_status,
                "new_status": new_status,
                "manager_email": iteration.manager_email if iteration else None,
                "assignee_email": task.owner_profile.email if task.__dict__.get("owner_profile") else task.assignee.email if task.assignee else None,
                "cascade_updates": cascade_updates,
                "reason": reason,
            },
            commit=False,
        )
        if not postponement and new_status in {TaskStatus.RESOLVED.value, TaskStatus.CLOSED.value}:
            # Postponed work may wait for this task; the command evaluates it once the change is complete.
            from app.services.task_reactivation_service import request_reactivation_check
            request_reactivation_check(self.db, task_id=task.id)
        # Delivery is intentionally asynchronous. Keep the legacy response field
        # honest: persistence of an intent is not the same as a sent email.
        return task, cascade_updates, False

    async def apply_postponement_transition(
        self,
        task: Task,
        new_status: str,
        *,
        reason: str,
        expected_version: Optional[int],
        automatic: bool = False,
    ) -> Task:
        """Move one locked leaf into or out of postponed, with the usual audit.

        An ``automatic`` move is the server's own decision, audited as the system.

        The caller has checked manage authority, the lifecycle and the
        postponement record; this writes the status, version, status log, event
        and webhook, then reconciles the ancestor chain. The command records the
        task so the write is authorized as the planning decision it is.
        """
        command = current_command(self.db)
        if command is None:
            raise RuntimeError("Postponement transitions require a command transaction")
        command.postponement_transitions.add(task.id)
        authority = self.db.info.get("authority")
        actor_type = "system" if automatic else "agent" if getattr(authority, "kind", None) == "agent" else "user"
        updated, _, _ = await self._apply_transition(
            task, new_status, reason=reason, actor_type=actor_type, expected_version=expected_version,
            automatic=False, postponement=True,
        )
        if updated.parent_id is not None:
            await self.reconcile_parent_chain(updated.parent_id, visited={updated.id}, commit=False)
        return updated

    async def reconcile_parent_chain(
        self,
        parent_id: int,
        *,
        visited: set[int] | None = None,
        commit: bool = True,
        reopened_task_id: int | None = None,
    ) -> None:
        """Reconcile each ancestor, carrying reopen authority only along affected parent links."""
        visited = set(visited or set())
        command = current_command(self.db)
        reopened_child_id = reopened_task_id
        previous_child_status = (command.reopened_tasks.get(reopened_task_id)
                                 if command is not None and reopened_task_id is not None else None)
        ancestor_id: int | None = parent_id
        while ancestor_id is not None:
            if ancestor_id in visited:
                raise ValueError(f"Task parent cycle detected while reconciling task {ancestor_id}.")
            visited.add(ancestor_id)

            parent = await self.task_service.get_by_id(ancestor_id)
            if parent is None:
                return
            children = list(parent.children)
            previous_parent_status = parent.status
            target_status = self.derive_parent_status([child.status for child in children]) if children else "planned"
            target_priority = min(child.priority for child in children) if children else parent.priority
            structural_change = (not parent.is_summary or parent.priority != target_priority
                                 or parent.effort_days != 0 or parent.effort_hours != 0 or parent.assignee_id is not None)
            reopen_transition = None
            if (command is not None and previous_child_status is not None
                    and target_status == TaskStatus.ACTIVE.value and target_status != previous_parent_status
                    and any(child.id == reopened_child_id and child.parent_id == parent.id
                            and child.project_id == parent.project_id and child.status == target_status for child in children)):
                # Propagate only if restoring the changed child's previous status changes this rollup.
                previous_rollup = self.derive_parent_status([
                    previous_child_status if child.id == reopened_child_id else child.status for child in children
                ])
                if previous_rollup != target_status:
                    reopen_transition = (parent.project_id, parent.id, previous_parent_status, target_status)
                    command.reopen_rollups.add(reopen_transition)

            # Keep summary normalization and the authorized status change in the same audit flush.
            with self.db.no_autoflush if reopen_transition is not None else nullcontext():
                self.db.info.setdefault("derived_rollups", set()).add(parent.id)
                parent.is_summary = True
                parent.effort_days = parent.effort_hours = 0.0
                parent.assignee_id = None
                parent.priority = target_priority
                parent.accepted_at = parent.accepted_by_principal_id = parent.accepted_version = None
                if target_status != parent.status:
                    ui_language = await resolve_runtime_ui_language(self.db)
                    await self._apply_transition(parent, target_status, reason=automatic_child_status_reason(ui_language),
                        actor_type="auto", expected_version=parent.version, automatic=True, reserve_version=True)
                elif structural_change:
                    await self.task_service.reserve_task_version(parent, parent.version)
                    await self.task_service.record_task_event(parent.id, "summary_reconciled", {"priority": target_priority, "status": target_status}, actor_type="auto")
            await self.db.flush()
            if command is not None and reopen_transition is not None:
                command.reopen_rollups.discard(reopen_transition)
            reopened_child_id = parent.id
            previous_child_status = previous_parent_status if reopen_transition is not None else None
            ancestor_id = parent.parent_id
        if commit:
            await commit_or_flush(self.db)

    async def cascade_update_dependents(
        self,
        source_task: Task,
        original_end_date: date,
        reason: str,
    ) -> list[dict]:
        """Shift planned dependent tasks when a predecessor is delayed."""
        if not source_task.end_date:
            return []
        delta = (source_task.end_date - original_end_date).days
        if delta <= 0:
            return []

        # Every planned task reached moves by the same delta, so each one is
        # visited and moved exactly once, however many dependency paths lead to
        # it. Walking every path instead moved a task once per path.
        cascade_updates: list[dict] = []
        seen: set[int] = {source_task.id}
        pending: deque[tuple[Task, str]] = deque([(source_task, reason)])
        while pending:
            predecessor, step_reason = pending.popleft()
            result = await self.db.execute(
                select(TaskDependency)
                .where(TaskDependency.depends_on_id == predecessor.id)
                .order_by(TaskDependency.task_id)
            )
            for dependency in result.scalars().all():
                if dependency.task_id in seen:
                    continue
                seen.add(dependency.task_id)
                shifted = await self._shift_dependent(
                    dependency.task_id, predecessor, delta, step_reason
                )
                if shifted is None:
                    continue
                dependent, update = shifted
                cascade_updates.append(update)
                if update["old_end_date"] and update["new_end_date"]:
                    pending.append((dependent, f"Cascade from '{predecessor.title}'"))
        return cascade_updates

    async def _shift_dependent(
        self,
        dependent_id: int,
        predecessor: Task,
        delta: int,
        reason: str,
    ) -> tuple[Task, dict] | None:
        """Move one planned dependent by ``delta`` days and record why."""
        dependent = await self.task_service.get_by_id(dependent_id)
        if dependent is None or dependent.status != TaskStatus.PLANNED.value:
            return None
        old_start = dependent.start_date
        old_end = dependent.end_date
        if dependent.start_date:
            dependent.start_date += timedelta(days=delta)
        if dependent.end_date:
            dependent.end_date += timedelta(days=delta)
        previous_version = dependent.version
        await self.task_service.reserve_task_version(dependent, dependent.version)
        from app.services.scheduler_service import rebind_queued_assignments
        await rebind_queued_assignments(self.db, dependent.id, previous_version, dependent.version)
        await self.task_service.record_task_event(
            dependent.id,
            "dates_cascaded",
            {
                "reason": reason,
                "source_task_id": predecessor.id,
                "old_start_date": old_start,
                "old_end_date": old_end,
                "new_start_date": dependent.start_date,
                "new_end_date": dependent.end_date,
                "version": dependent.version,
            },
            actor_type="auto",
        )
        return dependent, {
            "task_id": dependent.id,
            "task_title": dependent.title,
            "old_start_date": old_start,
            "old_end_date": old_end,
            "new_start_date": dependent.start_date,
            "new_end_date": dependent.end_date,
        }

    async def get_status_history(self, task_id: int) -> list[Any]:
        """Get status change history for a task."""
        result = await self.db.execute(
            select(TaskStatusLog)
            .where(TaskStatusLog.task_id == task_id)
            .order_by(TaskStatusLog.changed_at.desc(), TaskStatusLog.id.desc())
            .limit(MAX_BOUNDED_LIST_ITEMS + 1)
        )
        history = list(result.scalars().all())
        if len(history) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "task status history",
                MAX_BOUNDED_LIST_ITEMS,
            )
        return history

    async def get_overdue_tasks(self, iteration_id: int) -> Sequence[Task]:
        """Return open leaf delivery past its expected completion in the working zone."""
        from app.services.work_metrics import task_signals
        tasks = await self.task_service.get_all_tasks(iteration_id)
        overdue = []
        for task in tasks:
            project = task.__dict__.get("project")
            if task_signals(task, timezone=project.timezone if project else "UTC", composite=task.is_summary or bool(task.children))["is_overdue"]:
                overdue.append(task)
        overdue.sort(key=lambda task: (task.end_date, task.id))
        if len(overdue) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError("overdue task list", MAX_BOUNDED_LIST_ITEMS)
        return overdue

    async def get_iteration_status_history(
        self,
        iteration_id: int,
        limit: int = 50,
    ) -> list[Any]:
        """Get recent status history for one iteration."""
        result = await self.db.execute(
            select(TaskStatusLog, Task.title)
            .join(Task, TaskStatusLog.task_id == Task.id)
            .where(Task.iteration_id == iteration_id)
            .order_by(desc(TaskStatusLog.changed_at), TaskStatusLog.id.desc())
            .limit(limit)
        )
        history = []
        for log, title in result.all():
            log.task_title = title
            history.append(log)
        return history

    async def get_iteration_status_stats(self, iteration_id: int) -> list[dict]:
        """Aggregate transition counts for one iteration."""
        result = await self.db.execute(
            select(
                TaskStatusLog.from_status,
                TaskStatusLog.to_status,
                func.count(TaskStatusLog.id).label("count"),
            )
            .join(Task, TaskStatusLog.task_id == Task.id)
            .where(Task.iteration_id == iteration_id)
            .group_by(TaskStatusLog.from_status, TaskStatusLog.to_status)
        )
        return [
            {"from_status": from_status, "to_status": to_status, "count": count}
            for from_status, to_status, count in result.all()
        ]


@dataclass(frozen=True)
class ScheduleState:
    """What the capacity check says about applying an iteration's schedule now, without calculating one.

    ``read`` is false when the check itself was refused, so nothing is known. ``blockers`` are the findings
    that refuse an apply, apart from saved commitments, which a rebaseline may release; ``over_capacity``
    says that saved commitments already exceed capacity on some day.
    """

    read: bool
    blockers: list
    over_capacity: bool = False


async def auto_schedule_blockers(db: AsyncSession, iteration_id: int) -> ScheduleState:
    """Read what keeps an iteration's schedule from being applied now.

    Explaining a refusal never replaces it with another error: when the capacity projection itself is refused
    (hidden or missing profile, changed planning input) the state is unread and the plain refusal stands.
    """
    from app.commands import PlanningConflict
    from app.services.iteration_service import IterationService
    iteration = await IterationService(db).get_by_id(iteration_id)
    if iteration is None:
        return ScheduleState(False, [])
    if iteration.closed_on is not None:
        return ScheduleState(True, [{"code": "iteration_closed", "message": "the iteration is closed."}])
    from app.services.capacity_service import CapacityService
    from app.services.team_service import TeamService
    members = await TeamService(db).get_by_iteration(iteration.id)
    try:
        issues = await CapacityService(db).schedule_issues(iteration, members)
    except (AuthorityError, PlanningConflict):
        return ScheduleState(False, [])
    from app.services.quota_planning import blocking
    refusing = blocking(issues)
    return ScheduleState(True, [issue for issue in refusing if issue["code"] != "committed_capacity_exceeded"],
                         any(issue["code"] == "committed_capacity_exceeded" for issue in refusing))


@dataclass(frozen=True)
class IterationFacts:
    """What a schedule refusal needs to know about all the tasks of one iteration, read in one statement."""

    closed: bool
    # The project the iteration itself belongs to, or None.
    owner: int | None
    # Projects with a task in the iteration.
    projects: frozenset
    # Projects with a task that an apply may write, without a rebaseline reason and with one.
    written: frozenset
    written_with_reason: frozenset
    # Whether a rebaseline reason could release a saved commitment of this iteration.
    releasable: bool


async def iteration_facts(db: AsyncSession, iteration_id: int) -> IterationFacts:
    # An apply writes more than planned work. Which tasks it writes follows SchedulerService.schedule_iteration
    # and must change with it; the table of test_start_without_dates compares the words built from these
    # conditions with what the real preview and apply answer.
    deferred = effectively_deferred_ids()
    child = aliased(Task)
    # As _update_composite_task_dates: a parent takes the first start and the last end of its dated children,
    # without those that hold no schedule (_holds_no_schedule: deferred or postponed). It is written when
    # those differ from its own dates, whatever its state.
    counted = and_(child.start_date.is_not(None), child.end_date.is_not(None),
                   child.status != TaskStatus.POSTPONED.value, child.id.notin_(deferred))
    children = (select(child.parent_id, func.min(case((counted, child.start_date))).label("first"),
                       func.max(case((counted, child.end_date))).label("last"))
                .where(child.iteration_id == iteration_id, child.parent_id.is_not(None))
                .group_by(child.parent_id).subquery())
    stale_parent = and_(children.c.first.is_not(None),
                        or_(Task.start_date.is_distinct_from(children.c.first),
                            Task.end_date.is_distinct_from(children.c.last)))
    open_work = Task.status.in_([TaskStatus.PLANNED.value, TaskStatus.ACTIVE.value, TaskStatus.RESOLVED.value])
    # As all_leaf_tasks: the work an apply places or commits.
    live_leaf = and_(open_work, Task.canceled_at.is_(None), func.coalesce(Task.blocked_reason, "") == "",
                     Task.is_summary.is_(False), children.c.parent_id.is_(None), Task.id.notin_(deferred))
    dated = and_(Task.start_date.is_not(None), Task.end_date.is_not(None))
    # Planned work is cleared and placed again. Running work is written when a commitment is saved for it: its
    # first one, or with a reason also a new one.
    written = or_(stale_parent, and_(live_leaf, or_(Task.status == TaskStatus.PLANNED.value,
                                                    and_(dated, Task.baseline_revision == 0))))
    written_with_reason = or_(written, and_(live_leaf, dated))
    # A publish saves commitments only for work it places or finds running: not for these other rows.
    releasable = and_(
        Task.baseline_revision > 0, Task.canceled_at.is_(None), Task.blocked_reason.is_(None),
        Task.is_summary.is_(False), Task.is_deferred.is_(False), open_work)
    statement = (select(Task.project_id, Iteration.closed_on, Iteration.project_id,
                        func.max(case((written, 1), else_=0)),
                        func.max(case((written_with_reason, 1), else_=0)),
                        func.max(case((releasable, 1), else_=0)))
                 .join(Iteration, Iteration.id == Task.iteration_id)
                 .outerjoin(children, children.c.parent_id == Task.id)
                 .where(Task.iteration_id == iteration_id)
                 .group_by(Task.project_id, Iteration.closed_on, Iteration.project_id))
    # Only project ids and flags leave this read: the words name no project the caller cannot open.
    with internal_authority(db):
        rows = (await db.execute(statement)).all()
    return IterationFacts(
        closed=any(closed_on is not None for _, closed_on, *_ in rows),
        owner=next((owner for _, _, owner, *_ in rows), None),
        projects=frozenset(row[0] for row in rows),
        written=frozenset(project for project, _, _, plain, _, _ in rows if plain),
        written_with_reason=frozenset(project for project, _, _, _, reason, _ in rows if reason),
        releasable=any(row[-1] for row in rows))


def may_schedule(authority, project_id, facts: IterationFacts, *, with_reason: bool = False) -> bool:
    """Whether this caller would be let calculate and apply the schedule of a task's iteration.

    An apply needs read access to every project with work in the iteration, and the edit right on the
    iteration's own project and on every project with a task it may write. ``with_reason`` asks about an apply
    with a rebaseline reason, which may write more. This decides which words a refusal uses; the calculation
    and the apply decide for themselves.
    """
    if authority is None:
        return True
    if authority.kind == "agent" and not authority.scopes & {"planning:write", "admin"}:
        return False
    if not authority.allows(project_id, "edit"):
        return False
    if not all(authority.allows(item, "read") for item in facts.projects):
        return False
    written = facts.written_with_reason if with_reason else facts.written
    return all(authority.allows(item, "edit") for item in written | {facts.owner})


async def schedule_refusal(db: AsyncSession, task: Task, language, *, root_blocker: bool = False,
                           cache: dict | None = None) -> str:
    """The words for a task that lacks a scheduled date, from facts that are cheap to read.

    A refused start says why it was refused and what to do. As a root blocker only the next step is said, and
    capacity is not read. ``cache`` keeps what was read per iteration, for a caller with several tasks.
    """
    authority = db.info.get("authority")
    may_edit = authority is None or authority.allows(task.project_id, "edit")
    if task.iteration_id is None:
        return backlog_schedule_message(language, refused=not root_blocker, may_edit=may_edit)
    cache = {} if cache is None else cache
    if task.iteration_id not in cache:
        state = None if root_blocker else await auto_schedule_blockers(db, task.iteration_id)
        closed = state is not None and any(item["code"] == "iteration_closed" for item in state.blockers)
        cache[task.iteration_id] = (state, None if closed else await iteration_facts(db, task.iteration_id))
    state, facts = cache[task.iteration_id]
    if facts is None:
        return closed_iteration_schedule_message(language)
    if root_blocker and facts.closed:
        return closed_iteration_next_step(language)
    scheduler = may_schedule(authority, task.project_id, facts)
    missing_estimate = not task.effort_hours
    missing_assignee = task.assignee_id is None
    # A rebaseline reason is spoken of only where Plan may really ask for one, could use it, and would let this
    # caller give it.
    rebaseline = bool(state is not None and state.read and not state.blockers and not state.over_capacity
                      and facts.releasable and may_schedule(authority, task.project_id, facts, with_reason=True)
                      and not missing_estimate and not missing_assignee)
    return schedule_next_step_message(
        language, refused=not root_blocker, may_edit=may_edit, may_schedule=scheduler,
        missing_estimate=missing_estimate, missing_assignee=missing_assignee,
        blockers=None if state is None else state.blockers, rebaseline=rebaseline)
