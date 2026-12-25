"""Prerequisites that are accepted and only wait for their merge.

An assigned verifier's pass on Implemented work whose delivery pull request is not
verified as merged is kept as a pending approval of the exact submitted candidate
(see ``merge_approval_service``). While that approval still describes the work, the
prerequisite is *accepted, awaiting merge*:

- on an assigned agent verifier's approval a dependant may start on it, also where a
  delivery prerequisite would otherwise need the prerequisite closed and accepted; a
  person's or operator's approval lets it start only once the merge is verified and
  the prerequisite closed;
- starting records which prerequisites were accepted but not merged, with the
  approval each start relied on;
- no dependant can be accepted until its prerequisites are closed;
- an iteration that requires merged prerequisites keeps refusing the start;
- when the approval a start relied on is withdrawn or superseded, the dependant is
  flagged. Nothing is reverted: the dependant keeps its status and its dates.
"""

from __future__ import annotations

import json
from typing import Any, Iterable, Optional

from sqlalchemy import func, select

from app.models.agent import TaskEvent
from app.models.task import Task, TaskDependency
from app.models.task_merge_approval import TaskMergeApproval

START_EVENT = "started_on_accepted_prerequisites"
WITHDRAWN = "acceptance_withdrawn"
SUPERSEDED = "acceptance_superseded"


async def _latest_approvals(db, task_ids: Iterable[int]) -> dict[int, TaskMergeApproval]:
    ids = sorted(set(task_ids))
    if not ids:
        return {}
    newest = (select(func.max(TaskMergeApproval.id)).where(TaskMergeApproval.task_id.in_(ids))
              .group_by(TaskMergeApproval.task_id))
    rows = (await db.scalars(select(TaskMergeApproval).where(TaskMergeApproval.id.in_(newest)))).all()
    return {approval.task_id: approval for approval in rows}


def start_eligible(approval: Optional[TaskMergeApproval]) -> bool:
    from app.services.merge_approval_service import start_eligible as eligible
    return eligible(approval)


async def _current(db, task: Task, approval: Optional[TaskMergeApproval], *,
                   submission=None) -> Optional[TaskMergeApproval]:
    from app.services.merge_approval_service import stale_reasons
    if (approval is None or approval.state != "pending" or task.is_summary or task.canceled_at is not None
            or task.status != "resolved"):
        return None
    return None if await stale_reasons(db, task, approval, submission=submission) else approval


async def awaiting_merge_approval(db, task: Task, *, for_start: bool = False) -> Optional[TaskMergeApproval]:
    """The pending approval that keeps this task accepted, awaiting merge; None otherwise.

    Only the task's newest approval counts, and only while it still describes the
    current work: Implemented, uncanceled, the same evidence, context and submission.
    ``for_start`` counts only an approval a dependant may start on: an agent verifier's.
    """
    if task.is_summary or task.canceled_at is not None or task.status != "resolved":
        return None
    current = await _current(db, task, (await _latest_approvals(db, [task.id])).get(task.id))
    return current if not for_start or start_eligible(current) else None


async def awaiting_merge_approvals(db, tasks: Iterable[Task], *, for_start: bool = False) -> dict[int, TaskMergeApproval]:
    """The current awaiting-merge approval of each given task that has one (``for_start``: as above)."""
    candidates = {task.id: task for task in tasks
                  if not task.is_summary and task.canceled_at is None and task.status == "resolved"}
    latest = await _latest_approvals(db, candidates)
    from app.services.delivery_merge_gate import current_submissions
    submissions = await current_submissions(db, latest) if latest else {}
    result = {}
    for task_id, approval in latest.items():
        current = await _current(db, candidates[task_id], approval,
                                 submission=submissions.get(task_id, (None, None)))
        if current is not None and (not for_start or start_eligible(current)):
            result[task_id] = current
    return result


async def start_prerequisites(db, task: Task) -> list[Task]:
    """The open task prerequisites a start of this task relies on: its links and delivery task prerequisites."""
    from app.models.delivery_dependency import DeliveryDependency
    ordinary = select(TaskDependency.depends_on_id).where(TaskDependency.task_id == task.id)
    delivery = select(DeliveryDependency.prerequisite_task_id).where(
        DeliveryDependency.task_id == task.id, DeliveryDependency.prerequisite_task_id.is_not(None))
    ids = set((await db.scalars(ordinary)).all()) | set((await db.scalars(delivery)).all())
    if not ids:
        return []
    return list((await db.scalars(select(Task).where(Task.id.in_(ids), Task.status != "closed")
                                  .order_by(Task.id))).all())


async def accepted_unmerged(db, task: Task) -> list[dict[str, Any]]:
    """The prerequisites this task would start on that are accepted but not merged, with their approvals."""
    prerequisites = await start_prerequisites(db, task)
    approvals = await awaiting_merge_approvals(db, prerequisites, for_start=True)
    return [{"task_id": item.id, "title": item.title, "approval_id": approvals[item.id].id,
             "reviewed_task_version": approvals[item.id].reviewed_task_version,
             "commit_sha": approvals[item.id].commit_sha, "pr_url": approvals[item.id].pr_url}
            for item in prerequisites if item.id in approvals]


async def record_start(db, task_service, task: Task, entries: list[dict[str, Any]]) -> None:
    """Record which prerequisites a start relied on while they were accepted but not merged.

    A start that relied on none is recorded only when an earlier start of the same task
    was, so the newest record always describes the newest start.
    """
    if not entries:
        earlier = await db.scalar(select(TaskEvent.id).where(TaskEvent.task_id == task.id,
                                                            TaskEvent.event_type == START_EVENT).limit(1))
        if earlier is None:
            return
    summary = ("Started on prerequisites accepted and awaiting merge: "
               + ", ".join(f"task {entry['task_id']}" for entry in entries)) if entries else \
        "Started with no prerequisite awaiting merge"
    await task_service.record_task_event(task.id, START_EVENT, {"summary": summary, "prerequisites": entries})


async def _latest_start_records(db, task_ids: list[int]) -> dict[int, list[dict[str, Any]]]:
    if not task_ids:
        return {}
    records: dict[int, list[dict[str, Any]]] = {}
    for task_id, payload in (await db.execute(select(TaskEvent.task_id, TaskEvent.payload).where(
            TaskEvent.task_id.in_(task_ids), TaskEvent.event_type == START_EVENT).order_by(TaskEvent.id))).all():
        try:
            entries = json.loads(payload or "{}").get("prerequisites") or []
        except (TypeError, ValueError, AttributeError):
            entries = []
        records[task_id] = [entry for entry in entries if isinstance(entry, dict) and isinstance(entry.get("task_id"), int)]
    return records



async def acceptance_flags(db, tasks: Iterable[Task], *,
                           approvals: Optional[dict[int, Optional[TaskMergeApproval]]] = None) -> dict[int, list[dict[str, Any]]]:
    """Open work started on an accepted prerequisite whose acceptance was later withdrawn or superseded.

    A prerequisite that closed meanwhile is satisfied. One that still has the very approval
    the start relied on is still awaiting its merge. Any other state is flagged: a newer
    approval of another candidate supersedes the one the work started on; no current
    approval means the acceptance was withdrawn (rejected, resubmitted, reopened or canceled).
    ``approvals`` may map task IDs already read to their current approval (None for none);
    prerequisites not in it are read.
    """
    open_work = [task for task in tasks if task.status in {"active", "resolved"} and task.canceled_at is None]
    records = await _latest_start_records(db, [task.id for task in open_work])
    prerequisite_ids = {entry["task_id"] for entries in records.values() for entry in entries}
    if not prerequisite_ids:
        return {}
    prerequisites = {item.id: item for item in (await db.scalars(select(Task).where(Task.id.in_(prerequisite_ids)))).all()}
    known = dict(approvals or {})
    missing = [item for item_id, item in prerequisites.items() if approvals is None or item_id not in approvals]
    known.update(await awaiting_merge_approvals(db, missing))
    flags: dict[int, list[dict[str, Any]]] = {}
    for task_id, entries in records.items():
        for entry in entries:
            prerequisite = prerequisites.get(entry["task_id"])
            if prerequisite is None:
                continue  # Not readable here; the reader learns nothing about it.
            if prerequisite.status == "closed" and prerequisite.canceled_at is None:
                continue
            current = known.get(prerequisite.id)
            if current is not None and current.id == entry.get("approval_id"):
                continue
            flags.setdefault(task_id, []).append({
                "task_id": prerequisite.id, "title": prerequisite.title,
                "reason": SUPERSEDED if current is not None else WITHDRAWN,
                "approval_id": entry.get("approval_id"),
                "current_approval_id": current.id if current is not None else None,
            })
    return flags


PREREQUISITES_NOT_CLOSED = "prerequisites_not_closed"


class PrerequisitesNotClosed(ValueError):
    """Accepting work refused while prerequisites it links to are still open."""

    code = PREREQUISITES_NOT_CLOSED

    def __init__(self, task_id: int, visible: list[dict[str, Any]], hidden: int):
        self.task_id, self.prerequisites, self.hidden = task_id, visible, hidden
        parts = [f"task {item['task_id']} '{item['title']}' ({item['status']})" for item in visible]
        if hidden:
            parts.append(f"{hidden} more you cannot read")
        steps = " ".join(f"Close task {item['task_id']} first." for item in visible)
        super().__init__("Prerequisites must be closed before this work can be accepted: "
                         + ", ".join(parts) + "." + (f" {steps}" if steps else ""))

    def detail(self) -> dict[str, Any]:
        from app.refusal_next_steps import next_step_for
        return {"code": self.code, "message": str(self), "prerequisites": self.prerequisites,
                "hidden_prerequisites": self.hidden, "next_step": next_step_for(self.code, task_id=self.task_id)}


async def require_closed_prerequisites(db, task: Task, *, defer: bool = False) -> None:
    """Refuse accepting a task while a prerequisite it links to is still open.

    Work may start on a prerequisite that is only implemented, or accepted and awaiting
    its merge; accepting the work waits until each such prerequisite closed. A canceled
    prerequisite does not hold acceptance. The refusal names each open prerequisite the
    caller can read and only counts the others.

    ``defer`` is for a real acceptance inside a command: the check then runs when the
    command finishes, so one command may accept a dependency chain in any order, and the
    other acceptance checks report first. Availability probes check immediately.
    """
    from app.commands import current_command
    if defer and current_command(db) is not None:
        db.info.setdefault(PENDING_CHECKS, {})[task.id] = db.info.get("authority")
        return
    await _refuse_open_prerequisites(db, task.id, db.info.get("authority"))


PENDING_CHECKS = "closed_prerequisite_checks"


async def check_pending_prerequisites(db) -> None:
    """Run the closed-prerequisite checks a command deferred, against its final state."""
    pending = db.info.pop(PENDING_CHECKS, None) or {}
    for task_id, authority in sorted(pending.items()):
        await _refuse_open_prerequisites(db, task_id, authority)


async def _refuse_open_prerequisites(db, task_id: int, authority) -> None:
    from app.authority import internal_authority
    with internal_authority(db):
        rows = (await db.execute(select(Task.id, Task.title, Task.status, Task.project_id)
                                 .join(TaskDependency, TaskDependency.depends_on_id == Task.id).where(
            TaskDependency.task_id == task_id, Task.status != "closed", Task.canceled_at.is_(None))
            .order_by(Task.id))).all()
    if not rows:
        return
    visible = [{"task_id": row.id, "title": row.title, "status": row.status} for row in rows
               if authority is None or authority.allows(row.project_id, "read")]
    raise PrerequisitesNotClosed(task_id, visible, len(rows) - len(visible))


def response_tree(responses: Iterable[Any]) -> list[Any]:
    """Every response of the given trees, once."""
    nodes, seen, pending = [], set(), list(responses)
    while pending:
        node = pending.pop()
        if id(node) in seen:
            continue
        seen.add(id(node))
        nodes.append(node)
        pending.extend(getattr(node, "children", None) or [])
    return nodes


async def annotate(db, responses: Iterable[Any]) -> None:
    """Fill the accepted-awaiting-merge state, prerequisite flags and missing owner approvals on response trees.

    The trees hold tasks or Gantt rows; only tasks carry the missing owner approvals.
    """
    nodes = response_tree(responses)
    from app.services import task_approval_service
    await task_approval_service.annotate(db, nodes)
    candidates = {node.id for node in nodes if node.status in {"active", "resolved"}}
    if not candidates:
        return
    tasks = (await db.scalars(select(Task).where(Task.id.in_(candidates)))).all()
    records = await _latest_start_records(db, [task.id for task in tasks])
    prerequisite_ids = {entry["task_id"] for entries in records.values() for entry in entries} - candidates
    prerequisites = (await db.scalars(select(Task).where(Task.id.in_(prerequisite_ids)))).all() if prerequisite_ids else []
    # One read of the current approvals serves both the rows and their prerequisites.
    approvals = await awaiting_merge_approvals(db, [*tasks, *prerequisites])
    scanned = {item.id for item in (*tasks, *prerequisites)}
    flags = await acceptance_flags(db, tasks, approvals={**dict.fromkeys(scanned), **approvals})
    for node in nodes:
        node.accepted_awaiting_merge = node.id in approvals
        readiness = getattr(node, "agent_readiness", None)
        if node.accepted_awaiting_merge and readiness is not None and readiness.stage == "in_review":
            readiness.stage = "waiting_on_merge"
            readiness.stage_reason = "Work is accepted and waits only for its delivery merge; start rules apply only to planned tasks."
        node.prerequisite_acceptance_flags = flags.get(node.id, [])


def _collect(value, nodes, depth=0):
    from pydantic import BaseModel
    from app.schemas.gantt import GanttTask
    from app.schemas.task import TaskResponse
    if depth > 6 or value is None:
        return
    if isinstance(value, (TaskResponse, GanttTask)):
        nodes.append(value)
    elif isinstance(value, BaseModel):
        for name in type(value).model_fields:
            _collect(getattr(value, name, None), nodes, depth + 1)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _collect(item, nodes, depth + 1)
    elif isinstance(value, dict):
        for item in value.values():
            _collect(item, nodes, depth + 1)


async def annotate_result(db, result):
    """Annotate every task row a route returns; a returned task model becomes its response first."""
    from app.schemas.task import TaskResponse
    if isinstance(result, Task):
        result = TaskResponse.model_validate(result, from_attributes=True)
    elif isinstance(result, list) and result and all(isinstance(item, Task) for item in result):
        result = [TaskResponse.model_validate(item, from_attributes=True) for item in result]
    nodes: list[Any] = []
    _collect(result, nodes)
    if nodes:
        await annotate(db, nodes)
        from app.services import delivery_evidence
        await delivery_evidence.annotate(db, [node for node in response_tree(nodes) if isinstance(node, TaskResponse)])
    return result


def with_acceptance_state(endpoint):
    """Route decorator: fill accepted_awaiting_merge, acceptance flags and delivery_evidence on its task rows.

    The database session of the route (a session parameter, or a service's ``db``) is used
    while it is still open, before the response is serialized.
    """
    import functools
    from sqlalchemy.ext.asyncio import AsyncSession

    @functools.wraps(endpoint)
    async def wrapper(*args, **kwargs):
        result = await endpoint(*args, **kwargs)
        values = [*args, *kwargs.values()]
        db = next((value for value in values if isinstance(value, AsyncSession)), None) or next(
            (value.db for value in values if isinstance(getattr(value, "db", None), AsyncSession)), None)
        return result if db is None else await annotate_result(db, result)
    return wrapper
