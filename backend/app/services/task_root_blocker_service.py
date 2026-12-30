"""Find the task at the end of a dependency chain that is blocked for its own reason."""
from sqlalchemy import select

from app.models.task import Task, TaskDependency
from app.services.language_service import localized, resolve_runtime_ui_language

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

        Returns ``task_id``, ``title``, ``code``, ``message`` and ``next_action``. A branch that
        ends in a task with its own reason is preferred; otherwise the first incomplete task
        found is returned, and None when no readable incomplete dependency exists. Cycles and
        very long chains end the walk.
        """
        language = language or await resolve_runtime_ui_language(self.db)
        state = {"visited": {task_id}, "leaf": None, "language": language}
        task = await self.db.scalar(select(Task).where(Task.id == task_id))
        if task is None:
            return None
        found = await self._walk(task, state, 0)
        return found or state["leaf"]

    async def _incomplete_dependencies(self, task):
        """Incomplete prerequisites of a planned task, or incomplete children of a summary task, in one query."""
        if task.is_summary:
            statement = select(Task).where(Task.parent_id == task.id, Task.canceled_at.is_(None),
                Task.status.notin_(_COMPLETE)).order_by(Task.id)
        elif task.status == "planned":
            statement = (select(Task).join(TaskDependency, TaskDependency.depends_on_id == Task.id)
                .where(TaskDependency.task_id == task.id, Task.canceled_at.is_not(None) | Task.status.notin_(_COMPLETE))
                .order_by(TaskDependency.id))
        else:
            return []
        return list((await self.db.scalars(statement)).all())

    async def _walk(self, task, state, depth):
        if depth >= MAX_CHAIN_DEPTH:
            return None
        authority = self.db.info.get("authority")
        for dependency in await self._incomplete_dependencies(task):
            if dependency.id in state["visited"] or len(state["visited"]) >= MAX_TASKS_VISITED:
                continue
            state["visited"].add(dependency.id)
            if authority is not None and not authority.allows(dependency.project_id, "read"):
                continue
            own = await self._own_blocker(dependency, state["language"])
            if own is not None:
                return own
            deeper = await self._walk(dependency, state, depth + 1)
            if deeper is not None:
                return deeper
            if state["leaf"] is None and not dependency.is_summary:
                state["leaf"] = self._leaf(dependency, state["language"])
        return None

    @staticmethod
    def _result(task, code, message, next_action):
        return {"task_id": task.id, "title": task.title, "code": code, "message": message, "next_action": next_action}

    async def _deferred(self, task):
        seen, current = set(), task
        while current is not None and current.id not in seen:
            if current.is_deferred:
                return True
            seen.add(current.id)
            current = await self.db.get(Task, current.parent_id) if current.parent_id else None
        return False

    async def _own_blocker(self, task, language):
        if task.is_summary:
            return None
        if task.canceled_at:
            return self._result(task, "task_canceled",
                localized(language, "This task was canceled.", "Задача отменена."),
                localized(language, "Record a replacement task or reopen this one.",
                          "Создайте задачу-замену или переоткройте эту."))
        if task.blocked_reason:
            return self._result(task, "task_blocked",
                localized(language, f"This task is blocked: {task.blocked_reason}", f"Задача заблокирована: {task.blocked_reason}"),
                localized(language, "Resolve the block and unblock the task.", "Устраните блокировку и снимите её с задачи."))
        if task.status == "postponed":
            return await self._postponed(task, language)
        if await self._deferred(task):
            return self._result(task, "task_deferred",
                localized(language, "This task is deferred to the backlog.", "Задача отложена в бэклог."),
                localized(language, "Remove the deferral or drop the dependency on it.",
                          "Снимите откладывание или уберите зависимость от этой задачи."))
        if task.status != "planned":
            return None
        from app.services.delivery_dependency_service import DeliveryDependencyService
        holds = await DeliveryDependencyService(self.db).holds(task.id)
        if holds:
            item = holds[0]
            hold = item.get("hold") or {}
            code = item.get("reason") or hold.get("reason") or "prerequisite_not_ready"
            name = item.get("title")
            message = (localized(language, f"Delivery prerequisite '{name}' is not ready ({code}).",
                                 f"Поставочная предпосылка '{name}' не готова ({code}).") if name else
                       localized(language, f"A delivery prerequisite is not ready ({code}).",
                                 f"Поставочная предпосылка не готова ({code})."))
            return self._result(task, code, message, hold.get("next_action") or message)
        if not task.start_date or not task.end_date:
            from app.services.task_status_service import schedule_refusal
            return self._result(task, "execution_dates_missing",
                localized(language, "This task has no scheduled execution dates.", "У задачи не запланированы сроки исполнения."),
                await schedule_refusal(self.db, task, language, root_blocker=True))
        return None

    async def _postponed(self, task, language):
        from app.models.task_postponement import TaskReactivationRequirement
        from app.services.task_postponement_service import open_postponement
        postponement = await open_postponement(self.db, task.id)
        requirement = await self.db.scalar(select(TaskReactivationRequirement).where(
            TaskReactivationRequirement.postponement_id == postponement.id,
            TaskReactivationRequirement.met_at.is_(None)).order_by(TaskReactivationRequirement.position).limit(1)) if postponement else None
        needs = (requirement.description or requirement.kind) if requirement else None
        next_action = (localized(language, f"Reactivate task {task.id} once its requirement is met: {needs}.",
                                 f"Возобновите задачу {task.id}, когда выполнено условие: {needs}.") if needs else
                       localized(language, f"Reactivate task {task.id}.", f"Возобновите задачу {task.id}."))
        return self._result(task, "task_postponed",
            localized(language, "This task is postponed.", "Задача отложена."), next_action)

    @staticmethod
    def _leaf(task, language):
        return TaskRootBlockerService._result(
            task, "dependency_not_complete",
            localized(language, f"This task is {task.status}, not complete.", f"Задача не завершена (статус: {task.status})."),
            localized(language, f"Finish task {task.id} '{task.title}'.", f"Завершите задачу {task.id} '{task.title}'."))
