"""Find the task at the end of a dependency chain that is blocked for its own reason."""
from sqlalchemy import select

from app.models.task import Task, TaskDependency
from app.services.language_service import (
    localized,
    resolve_runtime_ui_language,
    task_requires_schedule_message,
)

MAX_CHAIN_DEPTH = 50
MAX_TASKS_VISITED = 500
_COMPLETE = {"resolved", "closed"}


def root_blocker_suffix(root, language="en"):
    """Sentence appended to a refusal that names the root blocker."""
    return localized(
        language,
        f" Root blocker: task {root['task_id']} '{root['title']}' ({root['code']}): {root['next_action']}",
        f" Первопричина: задача {root['task_id']} '{root['title']}' ({root['code']}): {root['next_action']}",
    )


class TaskRootBlockerService:
    def __init__(self, db):
        self.db = db

    async def root_blocker(self, task_id, *, language=None):
        """Walk the incomplete dependencies of a task to the first task blocked for its own reason.

        Returns ``task_id``, ``title``, ``code``, ``message`` and ``next_action``, or None when no
        incomplete, visible dependency is found. Cycles and very long chains end the walk.
        """
        language = language or await resolve_runtime_ui_language(self.db)
        return await self._walk(task_id, language, {task_id}, 0)

    async def _incomplete_dependencies(self, task_id):
        edges = (await self.db.scalars(select(TaskDependency).where(TaskDependency.task_id == task_id)
            .order_by(TaskDependency.id))).all()
        found = []
        for edge in edges:
            target = await self.db.scalar(select(Task).where(Task.id == edge.depends_on_id))
            if target is not None and (target.canceled_at or target.status not in _COMPLETE):
                found.append(target)
        return found

    async def _walk(self, task_id, language, visited, depth):
        if depth >= MAX_CHAIN_DEPTH:
            return None
        authority = self.db.info.get("authority")
        for dependency in await self._incomplete_dependencies(task_id):
            if dependency.id in visited or len(visited) >= MAX_TASKS_VISITED:
                continue
            visited.add(dependency.id)
            if authority is not None and not authority.allows(dependency.project_id, "read"):
                continue
            own = await self._own_blocker(dependency, language)
            if own is not None:
                return own
            deeper = await self._walk(dependency.id, language, visited, depth + 1)
            return deeper if deeper is not None else self._leaf(dependency, language)
        return None

    @staticmethod
    def _result(task, code, message, next_action):
        return {"task_id": task.id, "title": task.title, "code": code, "message": message, "next_action": next_action}

    async def _own_blocker(self, task, language):
        if task.canceled_at:
            return self._result(task, "task_canceled", "This task was canceled.",
                                "Record a replacement task or reopen this one.")
        if task.status != "planned":
            return None
        from app.services.delivery_dependency_service import DeliveryDependencyService
        holds = await DeliveryDependencyService(self.db).holds(task.id)
        if holds:
            item = holds[0]
            hold = item.get("hold") or {}
            code = item.get("reason") or hold.get("reason") or "prerequisite_not_ready"
            message = f"Delivery prerequisite '{item.get('title') or item.get('target_id')}' is not ready ({code})."
            return self._result(task, code, message, hold.get("next_action") or message)
        if not task.start_date or not task.end_date:
            return self._result(task, "execution_dates_missing", "This task has no scheduled execution dates.",
                                task_requires_schedule_message(language))
        return None

    @staticmethod
    def _leaf(task, language):
        return TaskRootBlockerService._result(
            task, "dependency_not_complete", f"This task is {task.status}, not complete.",
            localized(language, f"Finish task {task.id} '{task.title}'.", f"Завершите задачу {task.id} '{task.title}'."))
