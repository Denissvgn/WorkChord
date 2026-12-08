"""Record and read an owner's approval of a task, and the start gate a brief can make of it.

Agents cannot post discussion comments, so an owner's approval given elsewhere is
recorded here by a workspace operator or the project's PM agent, on the owner's
instruction and with a reason. The record is advisory: it never changes the task's
status, progress or acceptance and never counts as an independent review. A task
whose brief sets ``owner_approval_gate`` keeps the work that depends on it from
starting until an approval of it is recorded.
"""

from dataclasses import replace
from datetime import timedelta

from sqlalchemy import func, select

from app.authority import AuthorityError, internal_authority
from app.commands import PlanningConflict, atomic_command
from app.models.task import Task, TaskDependency
from app.models.task_approval import TaskApproval
from app.utils.time import utc_now


EVENT_TYPE = "owner_approval_recorded"
MAX_APPROVALS = 50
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


async def unmet_approval_gates(db, task_id) -> list[dict]:
    """The prerequisites of a task that gate its start on an owner's approval that is not recorded yet.

    A prerequisite is a dependency link or a delivery task prerequisite. Gates are read with
    server authority, so a prerequisite the caller cannot read still holds the start; its
    title is returned only to a caller who can read it.
    """
    from app.models.delivery_dependency import DeliveryDependency
    with internal_authority(db):
        ordinary = select(TaskDependency.depends_on_id).where(TaskDependency.task_id == task_id)
        delivery = select(DeliveryDependency.prerequisite_task_id).where(
            DeliveryDependency.task_id == task_id, DeliveryDependency.prerequisite_task_id.is_not(None))
        ids = set((await db.scalars(ordinary)).all()) | set((await db.scalars(delivery)).all())
        if not ids:
            return []
        rows = (await db.execute(select(Task.id, Task.title, Task.project_id, Task.brief, Task.canceled_at)
                                 .where(Task.id.in_(ids)).order_by(Task.id))).all()
        gated = [row for row in rows if row.canceled_at is None and approval_gate(row)]
        if not gated:
            return []
        approved = set((await db.scalars(select(TaskApproval.task_id).where(
            TaskApproval.task_id.in_([row.id for row in gated])).distinct())).all())
    authority = db.info.get("authority")
    return [{"task_id": row.id, "title": row.title if authority is None or authority.allows(row.project_id, "read") else None}
            for row in gated if row.id not in approved]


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
