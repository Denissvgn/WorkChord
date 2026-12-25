"""Whether a workspace owner did a task's work themselves, so that they may accept it as owner.

Where the project does not require a different review publisher, a signed-in owner or operator may
accept work they executed, with a reason, as an owner override. The rule holds only for work no
agent ever executed: one agent attempt, even a failed or rejected one, keeps the independent review
for good, also when a person finished the work later. Planning is not execution, so an agent that
filed the task, wrote its brief, assigned it, noted something on it or reviewed it does not count.
"""

import json

from sqlalchemy import and_, or_, select

from app.authority import internal_authority, may_override_as_owner
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.autonomy import AgentWorkPackage
from app.models.identity import Principal
from app.models.task_brief import TaskProgressRecord


# An agent resolves work only by executing it. A reactivation, which can also end in resolved,
# starts from postponed work and says nothing about who did it.
_EXECUTED_FROM = {"planned", "active"}


async def agent_executed(db, task) -> bool:
    """Whether any agent ever took up this task's work, whatever became of the attempt.

    An assignment that was only offered, queued or canceled does not count: beginning it creates a run
    in the same command, so the absence of a run is a reliable record that nothing began. A claim counts
    even without a run, because an agent that claims work directly may do it without recording a run.
    """
    from app.services.manual_provenance_service import AGENT_EXECUTION_EVENTS, recorded_provenances
    from app.services.task_replacement_service import carried_contributors
    # Read past the caller's own scope: an unreadable trace must never look like a missing one.
    with internal_authority(db):
        if task.claimed_by is not None:
            return True
        traces = (
            select(AgentRun.id).where(AgentRun.task_id == task.id),
            select(AgentTaskAssignment.id).where(
                AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.purpose == "execution",
                AgentTaskAssignment.state.in_(("accepted", "fulfilled"))),
            select(AgentWorkPackage.id).where(AgentWorkPackage.execution_task_id == task.id),
            select(TaskEvent.id).where(TaskEvent.task_id == task.id, or_(
                TaskEvent.event_type.in_(AGENT_EXECUTION_EVENTS),
                and_(TaskEvent.actor_type == "agent",
                     TaskEvent.event_type.in_(("task_claimed", "criterion_progress_recorded"))))),
            select(TaskProgressRecord.id).join(Principal, Principal.id == TaskProgressRecord.principal_id).where(
                TaskProgressRecord.original_task_id == task.id, Principal.kind != "human"),
        )
        for trace in traces:
            if await db.scalar(trace.limit(1)) is not None:
                return True
        payloads = await db.scalars(select(TaskEvent.payload).where(
            TaskEvent.task_id == task.id, TaskEvent.event_type == "status_changed", TaskEvent.actor_type == "agent"))
        if any(_resolved_by_execution(payload) for payload in payloads):
            return True
        records, _ = await recorded_provenances(db, task)
        if any(record is None or record["executor"].get("kind") != "human" for _, record in records):
            return True
        return bool(await carried_contributors(db, task))


def _resolved_by_execution(payload) -> bool:
    try:
        change = json.loads(payload or "{}")
    except (TypeError, ValueError):
        return True
    return (not isinstance(change, dict)
            or change.get("to_status") == "resolved" and change.get("from_status") in _EXECUTED_FROM)


def is_recorded_executor(db, task) -> bool:
    """Whether the caller is a signed-in owner or operator and the recorded executor of this task."""
    authority = db.info.get("authority")
    return may_override_as_owner(authority) and task.executed_by_principal_id == authority.principal_id


async def is_own_manual_work(db, task) -> bool:
    """Whether the caller may accept this work as an owner because they are its recorded executor and no agent worked on it."""
    return is_recorded_executor(db, task) and not await agent_executed(db, task)
