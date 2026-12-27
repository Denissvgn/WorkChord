"""Whether a workspace owner did a task's work themselves, so that they may accept it as owner.

Where the project does not require a different review publisher, a signed-in owner or operator may
accept work they executed, with a reason, as an owner override. The recorded history has to show it:
signed-in people took every step that began, resumed or ended the work, and no agent ever executed
any of it. One agent attempt, even a failed or rejected one, keeps the independent review for good,
also when a person finished the work later. A history with a gap, or with a step whose author is not
a signed-in person, keeps it too. Planning is not execution, so an agent that filed the task, wrote
its brief, assigned it, noted something on it or reviewed it does not count.
"""

import json

from sqlalchemy import select

from app.authority import internal_authority, may_override_as_owner
from app.models.agent import AgentRun, AgentTaskAssignment, TaskEvent
from app.models.autonomy import AgentWorkPackage
from app.models.identity import Principal
from app.models.recovery import TaskDeletionFence
from app.models.task import Task
from app.models.task_brief import TaskProgressRecord, TaskReviewRecord


# Why work is not the owner's own: an agent executed some of it, or the record does not show who did.
BY_AGENT, UNRECORDED = "by_agent", "unrecorded"
REFUSALS = {
    BY_AGENT: "An agent has worked on this task, so its work needs a reviewer who did not contribute.",
    UNRECORDED: "The task's record does not show that signed-in people did all of this work, so it needs a reviewer"
                " who did not contribute.",
}
_RESTORES = ("snapshot_task_restored", "backlog_snapshot_restored")
# Every event that moves a task from one status to another.
_LIFECYCLE_EVENTS = ("status_changed", "task_reopen", "task_hold_for_merge", *_RESTORES)
_WORKING = {"active", "resolved"}
_MAX_REPLACED_TASKS = 50


async def foreign_execution(db, task) -> str | None:
    """Why this is not only the work of signed-in people, or None when the record shows that it is.

    A replacement delivers the work of the task it replaces, so an attempt there counts here as well.
    """
    from app.services.task_replacement_service import replacing
    found, seen = None, set()
    # Read past the caller's own scope: an unreadable trace must never look like a missing one.
    with internal_authority(db):
        while task is not None:
            if task.id in seen or len(seen) == _MAX_REPLACED_TASKS:
                return found or UNRECORDED
            seen.add(task.id)
            for check in (_agent_traces, _lifecycle):
                reason = await check(db, task)
                if reason == BY_AGENT:
                    return reason
                found = found or reason
            relation = await replacing(db, task.id)
            task = await db.get_one(Task, relation.original_task_id) if relation is not None else None
    return found


async def _agent_traces(db, task) -> str | None:
    """What shows other execution without any change of status.

    An assignment that was only offered, queued or canceled does not count: beginning it creates a run
    in the same command, so the absence of a run is a reliable record that nothing began. A claim counts
    even without a run, because an agent that claims work directly may do it without recording a run.
    """
    from app.services.manual_provenance_service import AGENT_EXECUTION_EVENTS, recorded_provenances
    if task.claimed_by is not None:
        return BY_AGENT
    traces = (
        select(AgentRun.id).where(AgentRun.task_id == task.id),
        select(AgentTaskAssignment.id).where(
            AgentTaskAssignment.task_id == task.id, AgentTaskAssignment.purpose == "execution",
            AgentTaskAssignment.state.in_(("accepted", "fulfilled"))),
        select(AgentWorkPackage.id).where(AgentWorkPackage.execution_task_id == task.id),
        select(TaskEvent.id).where(TaskEvent.task_id == task.id,
                                   TaskEvent.event_type.in_((*AGENT_EXECUTION_EVENTS, "task_claimed"))),
    )
    for trace in traces:
        if await db.scalar(trace.limit(1)) is not None:
            return BY_AGENT
    # Evidence stays its author's after somebody replaces it.
    authors = set(await db.scalars(select(Principal.kind).select_from(TaskProgressRecord).outerjoin(
        Principal, Principal.id == TaskProgressRecord.principal_id).where(TaskProgressRecord.original_task_id == task.id)))
    records, _ = await recorded_provenances(db, task)
    authors |= {record["executor"].get("kind") if record else None for _, record in records}
    return BY_AGENT if "agent" in authors else UNRECORDED if authors - {"human"} else None


async def _lifecycle(db, task) -> str | None:
    """Whether signed-in people took every step from planned to the present status, with no step missing.

    An event names its author from the credential of the request. A shared key, an integration, a local
    browser without a signed-in person and a change without an event therefore all count as unrecorded.
    """
    # Deleting a task detaches its events, so a task restored under its old id has lost its history.
    if await db.scalar(select(TaskDeletionFence.original_task_id).where(TaskDeletionFence.original_task_id == task.id)) is not None:
        return UNRECORDED
    events = [(kind, actor_type, _fields(payload)) for kind, actor_type, payload in await db.execute(
        select(TaskEvent.event_type, TaskEvent.actor_type, TaskEvent.payload).where(
            TaskEvent.task_id == task.id, TaskEvent.event_type.in_(_LIFECYCLE_EVENTS)).order_by(TaskEvent.id))]
    authors = {fields.get("principal_id") for _, _, fields in events}
    people = set(await db.scalars(select(Principal.id).where(
        Principal.kind == "human", Principal.id.in_([item for item in authors if type(item) is int]))))
    # A rejection in review returns the work to its executor; the reviewer executes nothing.
    rejected = set(await db.scalars(select(TaskReviewRecord.task_version).where(
        TaskReviewRecord.original_task_id == task.id, TaskReviewRecord.verdict == "reject")))
    found, status, reached = None, "planned", {"planned"}
    for kind, actor_type, fields in events:
        if kind == "status_changed":
            before, after = fields.get("from_status"), fields.get("to_status")
            joined = before == status
            # Moving postponed work back into the plan, or back to resolved, executes nothing.
            executed = after in _WORKING and before != "postponed" and not (
                (before, after) == ("resolved", "active") and fields.get("version") in rejected)
        elif kind == "task_reopen":
            joined, after = True, "active" if status in {"active", "resolved", "closed"} else status
            executed = after == "active"
        elif kind == "task_hold_for_merge":
            joined, after, executed = status == "closed", "resolved", True
        else:
            after = fields.get("status")
            # A restore only returns to a state this task was in. Older restores do not name it.
            joined, executed = after in reached, after in _WORKING and after != status
        if executed and actor_type == "agent":
            return BY_AGENT
        if not joined or executed and not (actor_type == "user" and fields.get("principal_id") in people):
            found = UNRECORDED
        status = after
        reached.add(after)
    return found if status == task.status else UNRECORDED


def _fields(payload) -> dict:
    try:
        fields = json.loads(payload or "{}")
    except (TypeError, ValueError):
        return {}
    return fields if isinstance(fields, dict) else {}


def is_recorded_executor(db, task) -> bool:
    """Whether the caller is a signed-in owner or operator and the recorded executor of this task."""
    authority = db.info.get("authority")
    return may_override_as_owner(authority) and task.executed_by_principal_id == authority.principal_id


async def is_own_manual_work(db, task) -> bool:
    """Whether the caller may accept this work as an owner: they are its recorded executor and only people worked on it."""
    return is_recorded_executor(db, task) and await foreign_execution(db, task) is None
