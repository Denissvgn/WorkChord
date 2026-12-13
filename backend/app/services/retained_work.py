"""Project intentional handoffs from the existing append-only execution history.

A release alone can mean abandoned work. Only the exact canceled run's sealed
observation establishes retained output. Never expose the fence or run metadata.
"""
from __future__ import annotations

import json
from decimal import Decimal

from sqlalchemy import func, select

from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.schemas.task import RetainedWork

ESTIMATE = "agent.retained_estimate"
RELEASE = "agent.recovery_released"
LIFECYCLE = (
    "agent.work_began",
    "agent.work_submitted",
    "agent.work_recovery_required",
    "agent.recovery_requeued",
    RELEASE,
    "agent.verification_verdict",
)


def _payload(event):
    """Treat incomplete historical records as missing evidence."""
    try:
        value = json.loads(event.payload)
    except (ValueError, TypeError):
        return {}
    return value if isinstance(value, dict) else {}


def _hours(value):
    if type(value) in (float, int) and 0 < value <= 10000:
        return Decimal(str(value))
    return None


async def latest_events(db, task_ids, types):
    if not task_ids:
        return {}
    ranked = (
        select(TaskEvent.id.label("event_id"), func.row_number().over(
            partition_by=TaskEvent.task_id,
            order_by=(TaskEvent.created_at.desc(), TaskEvent.id.desc()),
        ).label("event_rank"))
        .where(TaskEvent.task_id.in_(task_ids), TaskEvent.event_type.in_(types))
        .subquery()
    )
    rows = await db.scalars(select(TaskEvent).join(ranked, TaskEvent.id == ranked.c.event_id)
                            .where(ranked.c.event_rank == 1))
    return {row.task_id: row for row in rows}


async def retained_work(db, tasks, *, events=None):
    """Read in batches, under the same visibility as the selected tasks."""
    idle = {t.id: t for t in tasks if t.status == "active" and not t.claim_id and not t.claimed_by
            and not t.canceled_at}
    if not idle:
        return {}
    if events is None:
        events = await latest_events(db, list(idle), LIFECYCLE)
    released = {}
    for task_id, event in events.items():
        if task_id in idle and event.event_type == RELEASE:
            ids = _payload(event).get("cancelled_run_ids")
            if isinstance(ids, list) and len(ids) == 1 and type(ids[0]) is int:
                released[task_id] = ids[0]
    if not released:
        return {}
    occupied = set(await db.scalars(select(AgentTaskAssignment.task_id).where(
        AgentTaskAssignment.task_id.in_(released.keys()), AgentTaskAssignment.state.in_(("queued", "accepted")))))
    occupied.update(await db.scalars(select(AgentRun.task_id).where(
        AgentRun.task_id.in_(released.keys()), AgentRun.status == "running")))
    runs = await db.execute(select(AgentRun.task_id, AgentRun.id, AgentRun.execution_provenance,
                                   AgentRun.actor_id, AgentRun.assignment_id, AgentRun.claim_generation)
                            .where(AgentRun.id.in_(released.values()), AgentRun.status == "canceled"))
    estimates = await latest_events(db, list(released), (ESTIMATE,))
    result = {}
    for task_id, run_id, provenance, actor_id, assignment_id, generation in runs:
        if task_id in occupied or released.get(task_id) != run_id:
            continue
        checkpoint = provenance.get("interruption_checkpoint") if isinstance(provenance, dict) else None
        if (not isinstance(checkpoint, dict) or checkpoint.get("output_state") != "retained"
                or checkpoint.get("source") != "sealed_worker_checkpoint"
                or tuple(checkpoint.get(key) for key in ("run_id", "actor_id", "assignment_id", "claim_generation"))
                != (run_id, actor_id, assignment_id, generation)):
            continue
        record = estimates.get(task_id)
        item = RetainedWork(run_id=run_id)
        if record and record.id > events[task_id].id:
            data = _payload(record)
            if (data.get("run_id") == run_id and data.get("task_id") == task_id
                    and data.get("task_version") == idle[task_id].version
                    and record.actor_id and record.actor_id == data.get("reviewed_by")
                    and _hours(data.get("remaining_hours")) is not None):
                try:
                    item = RetainedWork.model_validate(data)
                except ValueError:
                    pass  # Keep the original estimate for a malformed legacy record.
        result[task_id] = item
    return result


async def recovery_hours(db, task_ids):
    """Only carry an approved estimate into its exact PM-issued recovery assignment."""
    if not task_ids:
        return {}
    rows = await db.execute(select(AgentTaskAssignment.id, AgentTaskAssignment.task_id).where(
        AgentTaskAssignment.task_id.in_(task_ids), AgentTaskAssignment.queue_class == "recovery",
        AgentTaskAssignment.state.in_(("queued", "accepted")), AgentTaskAssignment.purpose == "execution"))
    owners = dict(rows.all())
    events = await latest_events(db, list(owners.values()), ("agent.recovery_requeued",))
    result = {}
    for task_id, event in events.items():
        data = _payload(event)
        assignment_id = data.get("assignment_id")
        hours = _hours(data.get("remaining_hours"))
        if type(assignment_id) is int and owners.get(assignment_id) == task_id and hours is not None:
            result[task_id] = (assignment_id, hours)
    return result


async def planning_hours(db, tasks):
    active = [task for task in tasks if task.status == "active"]
    pending = await retained_work(db, active)
    result = {key: Decimal(str(item.remaining_hours)) for key, item in pending.items()
              if item.remaining_hours is not None}
    ongoing = await recovery_hours(db, [task.id for task in active if task.id not in pending])
    result.update({key: hours for key, (_, hours) in ongoing.items()})
    return result
