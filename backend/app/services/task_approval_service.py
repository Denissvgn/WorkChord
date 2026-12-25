"""Record and read an owner's approval of a task, and the start gate a brief can make of it.

Agents cannot post discussion comments, so an owner's approval given elsewhere is
recorded here by a workspace operator or the project's PM agent, on the owner's
instruction and with a reason. The record is advisory: it never changes the task's
status, progress or acceptance and never counts as an independent review. A task
whose brief sets ``owner_approval_gate`` keeps the work that depends on it from
starting until an approval of it is recorded.

``unmet_gates`` is the one rule for that wait. The start refusal, the start blockers and
the signal on task and plan reads (``waits_for``, ``annotate``) all take their answer from it.
"""

from collections import defaultdict
from dataclasses import replace
from datetime import timedelta

from sqlalchemy import Text, cast, exists, func, select, union

from app.authority import AuthorityError, internal_authority
from app.commands import PlanningConflict, atomic_command
from app.models.task import Task, TaskDependency
from app.models.task_approval import TaskApproval
from app.utils.time import utc_now


EVENT_TYPE = "owner_approval_recorded"
MAX_APPROVALS = 50
# A read lists at most this many gates of one task; its total is always complete.
MAX_LISTED_GATES = 10
RECORDER_MESSAGE = "Only a workspace operator or the project's PM agent can record an owner's approval."


def approval_gate(task) -> bool:
    """Whether the task's brief names the owner's approval as a start gate for its dependants."""
    brief = task.brief if isinstance(getattr(task, "brief", None), dict) else None
    return bool(brief and brief.get("owner_approval_gate") is True)


def require_approval_recorder(db, project_id):
    """A workspace operator, or the project's PM agent, records an owner's approval.

    A worker or verifier agent may not, whatever its scopes, and neither may a paired observer.
    """
    authority = db.info.get("authority")
    if authority is None or authority.read_only:
        raise AuthorityError("approval_recorder_required", RECORDER_MESSAGE)
    if authority.kind == "agent":
        allowed = (authority.actor_role == "pm" and authority.actor_id is not None
                   and authority.allows(project_id, "manage"))
    else:
        allowed = authority.operator
    if not allowed:
        raise AuthorityError("approval_recorder_required", RECORDER_MESSAGE)
    return authority


def recorder_blockers(db, task):
    """Why an approval could not be recorded on this task now, as action blockers; empty when it can."""
    try:
        require_approval_recorder(db, task.project_id)
    except AuthorityError as exc:
        return [{"code": exc.code, "message": str(exc)}]
    if task.is_summary:
        return [{"code": "approval_requires_leaf_work", "message": "Record an owner's approval on leaf work, not on a summary."}]
    return []


def record_response(task, approval) -> dict:
    return {
        "id": approval.id, "task_id": approval.task_id, "approver_name": approval.approver_name,
        "approver_principal_id": approval.approver_principal_id, "approved_on": approval.approved_on,
        "task_version": approval.task_version, "brief_revision": approval.brief_revision,
        "artifact_revision": approval.artifact_revision, "note": approval.note, "reason": approval.reason,
        "recorded_by_kind": approval.recorded_by_kind, "recorded_by_principal_id": approval.recorded_by_principal_id,
        "recorded_by_actor_id": approval.recorded_by_actor_id, "recorded_by_name": approval.recorded_by_name,
        "created_at": approval.created_at,
        "current": (approval.brief_revision, approval.artifact_revision) == (task.brief_revision, task.artifact_revision),
    }


async def approvals_for(db, task, *, limit=MAX_APPROVALS) -> list[dict]:
    """The task's recorded approvals, newest first."""
    rows = (await db.scalars(select(TaskApproval).where(TaskApproval.task_id == task.id)
                             .order_by(TaskApproval.id.desc()).limit(limit))).all()
    return [record_response(task, row) for row in rows]


async def unmet_gates(db, task_ids) -> dict[int, list]:
    """For each task, the prerequisites that gate its start on an owner's approval that is not recorded yet.

    A prerequisite is a dependency link or a delivery task prerequisite. Gates are read with
    server authority, so a prerequisite the caller cannot read still holds the start. The rows
    are for the server: show a caller only what ``_readable`` allows. Any number of tasks takes
    one query.
    """
    from app.models.delivery_dependency import DeliveryDependency
    from app.models.task_acceptance import acceptance_exists
    ids = set(task_ids)
    if not ids:
        return {}
    ordinary = select(TaskDependency.task_id.label("waiting_id"), TaskDependency.depends_on_id.label("gate_id")).where(
        TaskDependency.task_id.in_(ids))
    delivery = select(DeliveryDependency.task_id, DeliveryDependency.prerequisite_task_id).where(
        DeliveryDependency.task_id.in_(ids), DeliveryDependency.prerequisite_task_id.is_not(None))
    links = union(ordinary, delivery).subquery("approval_gate_links")
    statement = (select(links.c.waiting_id, Task.id, Task.title, Task.project_id, Task.status, Task.is_summary,
                        Task.brief, acceptance_exists(Task.__table__).label("accepted"))
                 .join(Task, Task.id == links.c.gate_id)
                 .where(Task.canceled_at.is_(None), ~exists().where(TaskApproval.task_id == Task.id),
                        # Leaves large briefs without the field unread; approval_gate decides on the rest.
                        cast(Task.brief, Text).contains("owner_approval_gate"))
                 .order_by(links.c.waiting_id, Task.id))
    with internal_authority(db):
        rows = (await db.execute(statement)).all()
    waits = defaultdict(list)
    for row in rows:
        if approval_gate(row):
            waits[row.waiting_id].append(row)
    return dict(waits)


def _readable(db, project_id) -> bool:
    authority = db.info.get("authority")
    return authority is None or authority.allows(project_id, "read")


async def unmet_approval_gates(db, task_id) -> list[dict]:
    """The unmet gates of one task, with a title only for a caller who can read the prerequisite."""
    return [{"task_id": row.id, "title": row.title if _readable(db, row.project_id) else None}
            for row in (await unmet_gates(db, [task_id])).get(task_id, [])]


def _gate_view(db, row) -> dict:
    """One unmet gate as this caller may see it, and whether this caller could record its approval now."""
    from app.refusal_next_steps import approval_record_commands
    blockers = recorder_blockers(db, row)
    view = {"task_id": row.id, "can_record": not blockers,
            "record_blocker": blockers[0]["code"] if blockers else None,
            "record_commands": {} if blockers else approval_record_commands(row.id)}
    if _readable(db, row.project_id):
        view.update(title=row.title, status=row.status, accepted=bool(row.accepted))
    return view


def _wait_step(task_id, gates) -> dict:
    """The step this caller can take about the wait: record an approval, repair the gate, or ask a recorder."""
    from app.refusal_next_steps import next_step_for
    if any(gate["can_record"] for gate in gates):
        return next_step_for("owner_approval_required", task_id=task_id)
    summary = next((gate for gate in gates if gate["record_blocker"] == "approval_requires_leaf_work"), None)
    if summary is not None:
        return next_step_for(None, task_id=summary["task_id"], variant="move_approval_gate")
    return next_step_for("approval_recorder_required")


async def waits_for(db, task_ids) -> dict:
    """The missing-approval signal of each task that has one, for tasks whose start is still ahead."""
    from app.schemas.task_approval import OwnerApprovalWait
    signals = {}
    for task_id, rows in (await unmet_gates(db, task_ids)).items():
        gates = [_gate_view(db, row) for row in rows]
        # Judged on every gate, so a step never depends on where the list is cut.
        signals[task_id] = OwnerApprovalWait(total=len(gates), gates=gates[:MAX_LISTED_GATES],
                                             next_step=_wait_step(task_id, gates))
    return signals


async def annotate(db, responses) -> None:
    """Fill ``owner_approval_wait`` on the task responses whose start is still ahead: planned, uncanceled leaves."""
    from app.schemas.task import TaskResponse
    waiting = [item for item in responses if isinstance(item, TaskResponse) and item.status == "planned"
               and item.canceled_at is None and not item.is_composite]
    signals = await waits_for(db, {item.id for item in waiting})
    for item in waiting:
        item.owner_approval_wait = signals.get(item.id)


def gate_message(waits) -> str:
    names = ", ".join(f"'{item['title']}' (ID {item['task_id']})" if item.get("title") else f"task {item['task_id']}"
                      for item in waits)
    return (f"This work starts after the owner's approval of {names} is recorded: its brief names that approval as a "
            "start gate. A workspace operator or the project's PM agent records it on the owner's instruction.")


async def require_approval_gates(db, task_id) -> None:
    """Refuse a start while a prerequisite's owner-approval gate is not met."""
    waits = await unmet_approval_gates(db, task_id)
    if waits:
        raise PlanningConflict("owner_approval_required", gate_message(waits))


class TaskApprovalService:
    def __init__(self, db):
        self.db = db

    @property
    def tasks(self):
        from app.services.task_service import TaskService
        return TaskService(self.db)

    async def read(self, task_id) -> dict:
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            raise LookupError("Task not found or inaccessible")
        from app.authority import require_project
        require_project(self.db, task.project_id)
        return {"task_id": task.id, "approval_gate": approval_gate(task), "approvals": await approvals_for(self.db, task),
                "waiting_on": await unmet_approval_gates(self.db, task.id), "advisory": True}

    async def record(self, task_id, data, *, commit=True) -> dict:
        """Record the owner's approval of one task; the audit carries the record's reason."""
        hint = await self.db.scalar(select(Task).where(Task.id == task_id))
        if hint is None:
            raise LookupError("Task not found or inaccessible")
        authority = require_approval_recorder(self.db, hint.project_id)
        reason = data.reason or (authority.reason.strip() if authority.reason else None)
        if not reason:
            raise AuthorityError("approval_reason_required",
                "Say why this approval is recorded: send a reason, or the X-Command-Reason header.", 422)
        self.db.info["authority"] = replace(authority, reason=reason[:2000])
        try:
            return await self._record(task_id, data, reason[:2000], commit=commit)
        finally:
            self.db.info["authority"] = authority

    @atomic_command
    async def _record(self, task_id, data, reason, *, commit=True):
        await self.tasks._lock_task_scope(task_id)
        task = await self.tasks.get_by_id(task_id)
        if task is None:
            raise LookupError("Task not found or inaccessible")
        authority = require_approval_recorder(self.db, task.project_id)
        if task.is_summary:
            raise PlanningConflict("approval_requires_leaf_work", "Record an owner's approval on leaf work, not on a summary.")
        if (task.brief_revision, task.artifact_revision) != (data.brief_revision, data.artifact_revision):
            raise PlanningConflict("approval_revision_stale",
                f"The task is at brief revision {task.brief_revision} and artifact revision {task.artifact_revision}. "
                "Read it again and confirm the owner approved its current state.")
        today = utc_now().date()
        approved_on = data.approved_on or today
        # A day of slack for a recorder west or east of UTC.
        if approved_on > today + timedelta(days=1):
            raise ValueError("approved_on cannot be in the future")
        count = await self.db.scalar(select(func.count(TaskApproval.id)).where(TaskApproval.task_id == task.id))
        if count >= MAX_APPROVALS:
            raise PlanningConflict("approval_record_limit",
                f"This task already has {MAX_APPROVALS} recorded approvals, the most a read returns.")
        approver_name = data.approver_name
        if data.approver_principal_id is not None:
            from app.models.identity import Principal
            # Identity rows are server-owned; the recorder's read scope does not decide who approved.
            with internal_authority(self.db):
                principal = await self.db.scalar(select(Principal).where(Principal.id == data.approver_principal_id))
            if principal is None or principal.kind != "human":
                raise ValueError("approver_principal_id must name a person")
            approver_name = approver_name or principal.display_name
        kind, name = await self._recorder(authority)
        approval = TaskApproval(
            task_id=task.id, approver_name=approver_name[:255], approver_principal_id=data.approver_principal_id,
            approved_on=approved_on, task_version=task.version, brief_revision=task.brief_revision,
            artifact_revision=task.artifact_revision, note=data.note, reason=reason, recorded_by_kind=kind,
            recorded_by_principal_id=authority.principal_id, recorded_by_actor_id=authority.actor_id if kind == "pm_agent" else None,
            recorded_by_name=name)
        self.db.add(approval)
        await self.db.flush()
        await self.tasks.record_task_event(task.id, EVENT_TYPE, {
            "approval_id": approval.id, "approver_name": approval.approver_name,
            "approver_principal_id": approval.approver_principal_id, "approved_on": approval.approved_on.isoformat(),
            "brief_revision": approval.brief_revision, "artifact_revision": approval.artifact_revision,
            "recorded_by_kind": kind, "recorded_by_name": name, "reason": reason, "note": data.note,
            "summary": f"Owner approval by {approval.approver_name} recorded on the owner's instruction.",
            "gates_dependants": approval_gate(task)})
        await self.db.flush()
        return record_response(task, approval)

    async def _recorder(self, authority):
        """How the recorder is named on the record: its kind and display name."""
        from app.models.agent import AgentActor
        from app.models.identity import Principal
        with internal_authority(self.db):
            if authority.kind == "agent":
                actor = await self.db.scalar(select(AgentActor).where(AgentActor.id == authority.actor_id))
                return "pm_agent", actor.display_name if actor is not None else None
            if authority.kind == "human" and authority.principal_id is not None:
                principal = await self.db.scalar(select(Principal).where(Principal.id == authority.principal_id))
                return "person", principal.display_name if principal is not None else None
        if authority.kind == "system":
            return "operator_key", None
        return "local_operator", None
