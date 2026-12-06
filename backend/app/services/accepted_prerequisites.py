"""Prerequisites that are accepted and only wait for their merge.

An assigned verifier's pass on Implemented work whose delivery pull request is not
verified as merged is kept as a pending approval of the exact submitted candidate
(see ``merge_approval_service``). While that approval still describes the work, the
prerequisite is *accepted, awaiting merge*:

- a dependant may start on it, also where a delivery prerequisite would otherwise
  need the prerequisite closed and accepted;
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

from sqlalchemy import select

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
    latest: dict[int, TaskMergeApproval] = {}
    for approval in (await db.scalars(select(TaskMergeApproval).where(TaskMergeApproval.task_id.in_(ids))
                                      .order_by(TaskMergeApproval.id))).all():
        latest[approval.task_id] = approval
    return latest


async def _current(db, task: Task, approval: Optional[TaskMergeApproval]) -> Optional[TaskMergeApproval]:
    from app.services.merge_approval_service import stale_reasons
    if (approval is None or approval.state != "pending" or task.is_summary or task.canceled_at is not None
            or task.status != "resolved"):
        return None
    return None if await stale_reasons(db, task, approval) else approval


async def awaiting_merge_approval(db, task: Task) -> Optional[TaskMergeApproval]:
    """The pending approval that keeps this task accepted, awaiting merge; None otherwise.

    Only the task's newest approval counts, and only while it still describes the
    current work: Implemented, uncanceled, the same evidence, context and submission.
    """
    if task.is_summary or task.canceled_at is not None or task.status != "resolved":
        return None
    return await _current(db, task, (await _latest_approvals(db, [task.id])).get(task.id))


async def awaiting_merge_approvals(db, tasks: Iterable[Task]) -> dict[int, TaskMergeApproval]:
    """The current awaiting-merge approval of each given task that has one."""
    candidates = {task.id: task for task in tasks
                  if not task.is_summary and task.canceled_at is None and task.status == "resolved"}
    latest = await _latest_approvals(db, candidates)
    result = {}
    for task_id, approval in latest.items():
        current = await _current(db, candidates[task_id], approval)
        if current is not None:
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
    approvals = await awaiting_merge_approvals(db, prerequisites)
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


async def acceptance_flags(db, tasks: Iterable[Task]) -> dict[int, list[dict[str, Any]]]:
    """Open work started on an accepted prerequisite whose acceptance was later withdrawn or superseded.

    A prerequisite that closed meanwhile is satisfied. One that still has the very approval
    the start relied on is still awaiting its merge. Any other state is flagged: a newer
    approval of another candidate supersedes the one the work started on; no current
    approval means the acceptance was withdrawn (rejected, resubmitted, reopened or canceled).
    """
    open_work = [task for task in tasks if task.status in {"active", "resolved"} and task.canceled_at is None]
    records = await _latest_start_records(db, [task.id for task in open_work])
    prerequisite_ids = {entry["task_id"] for entries in records.values() for entry in entries}
    if not prerequisite_ids:
        return {}
    prerequisites = {item.id: item for item in (await db.scalars(select(Task).where(Task.id.in_(prerequisite_ids)))).all()}
    approvals = await awaiting_merge_approvals(db, prerequisites.values())
    flags: dict[int, list[dict[str, Any]]] = {}
    for task_id, entries in records.items():
        for entry in entries:
            prerequisite = prerequisites.get(entry["task_id"])
            if prerequisite is None:
                continue  # Not readable here; the reader learns nothing about it.
            if prerequisite.status == "closed" and prerequisite.canceled_at is None:
                continue
            current = approvals.get(prerequisite.id)
            if current is not None and current.id == entry.get("approval_id"):
                continue
            flags.setdefault(task_id, []).append({
                "task_id": prerequisite.id, "title": prerequisite.title,
                "reason": SUPERSEDED if current is not None else WITHDRAWN,
                "approval_id": entry.get("approval_id"),
                "current_approval_id": current.id if current is not None else None,
            })
    return flags


async def require_closed_prerequisites(db, task: Task) -> None:
    """Refuse accepting a task while a prerequisite it links to is still open.

    Work may start on a prerequisite that is only implemented, or accepted and awaiting
    its merge; accepting the work waits until each such prerequisite closed. A canceled
    prerequisite does not hold acceptance.
    """
    open_ids = (await db.scalars(select(Task.id).join(TaskDependency, TaskDependency.depends_on_id == Task.id).where(
        TaskDependency.task_id == task.id, Task.status != "closed", Task.canceled_at.is_(None))
        .order_by(Task.id))).all()
    if open_ids:
        names = ", ".join(f"task {task_id}" for task_id in open_ids)
        raise ValueError(f"Prerequisites must be closed before this work can be accepted: {names} is still open.")


async def annotate(db, responses: Iterable[Any]) -> None:
    """Fill the accepted-awaiting-merge state and prerequisite flags on response trees (tasks or Gantt rows)."""
    nodes, pending = [], list(responses)
    while pending:
        node = pending.pop()
        nodes.append(node)
        pending.extend(getattr(node, "children", None) or [])
    candidates = [node.id for node in nodes if node.status in {"active", "resolved"}]
    if not candidates:
        return
    tasks = (await db.scalars(select(Task).where(Task.id.in_(candidates)))).all()
    approvals = await awaiting_merge_approvals(db, tasks)
    flags = await acceptance_flags(db, tasks)
    for node in nodes:
        node.accepted_awaiting_merge = node.id in approvals
        node.prerequisite_acceptance_flags = flags.get(node.id, [])
