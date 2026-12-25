"""Classify Pipeline work and load only the response graphs a reader requests."""

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
import json
from typing import get_args

from sqlalchemy import select, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.authority import internal_authority
from app.models.agent import AgentRun, AgentTaskAssignment
from app.models.delivery_dependency import DeliveryDependency
from app.models.iteration import Iteration
from app.models.label import Label, LabelGroup
from app.models.task import Task, TaskDependency, TaskStatus
from app.query_limits import CollectionLimitExceededError, MAX_BOUNDED_LIST_ITEMS
from app.schemas.agent import (
    AgentPipelinePage, AgentPipelinePageQuery, AgentPipelineRecoveryTask, AgentPipelineStage, AgentReworkHandoff,
)
from app.schemas.task import TaskResponse
from app.services.agent_readiness import evaluate_agent_readiness
from app.services.delivery_dependency_service import DeliveryDependencyService
from app.services.pipeline_filters import has_task_filters, task_matches_pipeline_filters
from app.services.review_provenance import ReworkReadCache
from app.services.task_service import TaskService
from app.services.work_metrics import effective_work_flags, effectively_deferred_ids
from app.utils.time import as_utc, utc_now


STAGES = get_args(AgentPipelineStage)
SCAN_BATCH = 128


class InvalidPipelineCursor(ValueError):
    """A continuation cursor belongs to a different stage or filter set."""


@dataclass(frozen=True)
class _ColumnTask:
    id: int
    priority: int
    stage: AgentPipelineStage
    flags: dict[str, bool]
    handoff: AgentReworkHandoff | None

    @property
    def position(self) -> tuple[int, int]:
        return (self.priority, self.id)


class PipelineReadService:
    def __init__(self, db: AsyncSession, tasks: TaskService):
        self.db = db
        self.tasks = tasks

    @staticmethod
    def _eligible():
        return select(Task).where(
            Task.status.notin_(("closed", "postponed")), Task.canceled_at.is_(None),
            Task.is_deferred.is_(False), Task.id.notin_(effectively_deferred_ids()),
        ).order_by(Task.priority, Task.id)

    @staticmethod
    def _task_options(*, full: bool):
        children = selectinload(Task.children)
        edge = selectinload(Task.dependencies).selectinload(TaskDependency.depends_on)
        options = [
            selectinload(Task.project), selectinload(Task.assignee), selectinload(Task.claimed_agent),
            children.selectinload(Task.project), children.selectinload(Task.assignee),
            children.selectinload(Task.dependencies).selectinload(TaskDependency.depends_on), edge,
        ]
        if full:
            options.extend((
                selectinload(Task.milestone), selectinload(Task.parent),
                selectinload(Task.external_links), selectinload(Task.request_source_links),
                children.selectinload(Task.milestone), children.selectinload(Task.claimed_agent),
                children.selectinload(Task.external_links), children.selectinload(Task.request_source_links),
            ))
        return options

    async def legacy(self) -> dict[str, list[TaskResponse]]:
        rows = list((await self.db.scalars(self._eligible().options(
            *self._task_options(full=True),
        ).limit(MAX_BOUNDED_LIST_ITEMS + 1))).unique().all())
        if len(rows) > MAX_BOUNDED_LIST_ITEMS:
            raise CollectionLimitExceededError("agent pipeline", MAX_BOUNDED_LIST_ITEMS)
        entries = await self._classify(rows, utc_now(), ReworkReadCache())
        columns: dict[str, list[TaskResponse]] = {stage: [] for stage in STAGES}
        for entry, response in zip(entries, await self._responses(entries, {task.id: task for task in rows}), strict=True):
            columns[entry.stage].append(response)
        return columns

    async def page(self, query: AgentPipelinePageQuery) -> AgentPipelinePage:
        scope_digest = sha256(query.model_dump_json(exclude={"stage", "limit", "cursor"}).encode()).hexdigest()[:20]
        after = self._cursor_position(query, scope_digest)
        statement = self._eligible().options(*self._task_options(full=False))
        if query.project_id is not None:
            statement = statement.where(Task.project_id == query.project_id)
        if query.iteration_id is not None or query.backlog:
            statement = statement.where(Task.iteration_id == query.iteration_id)
        group_slugs = set()
        if query.label_group_keys:
            group_slugs.update((await self.db.scalars(
                select(Label.slug).join(LabelGroup).where(LabelGroup.key.in_(query.label_group_keys))
            )).all())

        counts = dict.fromkeys(STAGES, 0)
        first_rows: dict[str, list[_ColumnTask]] = {stage: [] for stage in STAGES}
        agents = set()
        require_filters = has_task_filters(query)
        search = query.search.lower()
        now = utc_now()
        read = ReworkReadCache()
        position = None
        while True:
            batch_query = statement if position is None else statement.where(tuple_(Task.priority, Task.id) > position)
            batch = list((await self.db.scalars(batch_query.limit(SCAN_BATCH))).unique().all())
            if not batch:
                break
            position = (batch[-1].priority, batch[-1].id)
            # Search and scope are applied before stage classification. No page derives its results from a capped graph.
            rows = {task.id: task for task in batch if search in f"{task.title} {task.description or ''}".lower()}
            for entry in await self._classify(list(rows.values()), now, read):
                task = rows[entry.id]
                names = {name for name in (
                    task.claimed_agent.display_name if task.claimed_agent else None,
                    task.assignee.name if task.assignee else None,
                ) if name}
                if require_filters and not task_matches_pipeline_filters(
                    self.tasks.task_to_response(task, effective_flags=entry.flags), query, group_slugs,
                ):
                    continue
                agents.update(names)
                if query.agent and query.agent not in names:
                    continue
                counts[entry.stage] += 1
                if query.stage is not None and query.stage != entry.stage:
                    continue
                if (after is None or entry.position > after) and len(first_rows[entry.stage]) <= query.limit:
                    first_rows[entry.stage].append(entry)
            if len(batch) < SCAN_BATCH:
                break

        stage = query.stage or next((stage for stage in STAGES if counts[stage]), STAGES[0])
        selected = first_rows[stage][:query.limit]
        models = {}
        if selected:
            models = {task.id: task for task in (await self.db.scalars(
                select(Task).where(Task.id.in_([entry.id for entry in selected]))
                .options(*self._task_options(full=True)).execution_options(populate_existing=True)
            )).unique().all()}
        cursor = None
        if len(first_rows[stage]) > query.limit:
            last = selected[-1]
            cursor = f"{stage}:{scope_digest}:{last.priority}:{last.id}"
        return AgentPipelinePage(
            stage=stage, counts=counts, agents=sorted(agents), next_cursor=cursor,
            items=[AgentPipelineRecoveryTask.model_validate(item, from_attributes=True)
                   for item in await self._responses(selected, models)],
        )

    @staticmethod
    def _cursor_position(query: AgentPipelinePageQuery, digest: str) -> tuple[int, int] | None:
        if query.cursor is None:
            return None
        try:
            stage, scope, priority, task_id = query.cursor.split(":")
            position = (int(priority), int(task_id))
            if stage != query.stage or scope != digest or position[1] < 1:
                raise ValueError
            return position
        except ValueError as exc:
            raise InvalidPipelineCursor("Invalid Pipeline cursor for this stage or scope") from exc

    async def _classify(self, tasks: list[Task], now: datetime, read: ReworkReadCache) -> list[_ColumnTask]:
        if not tasks:
            return []
        from app.services.agent_work_service import AgentWorkService

        work = AgentWorkService(self.db)
        ancestry = await work.policy_ancestry(tasks, collection="agent pipeline task ancestry")
        flags = {task.id: effective_work_flags(task, by_id=ancestry) for task in tasks}
        tasks = [task for task in tasks if not flags[task.id]["effective_is_deferred"]]
        ids = [task.id for task in tasks]
        running = set((await self.db.scalars(
            select(AgentRun.task_id).where(AgentRun.task_id.in_(ids), AgentRun.status == "running")
        )).all())
        assignments = {a.task_id: a for a in (await self.db.scalars(select(AgentTaskAssignment).where(
            AgentTaskAssignment.task_id.in_(ids), AgentTaskAssignment.purpose == "execution",
            AgentTaskAssignment.state.in_(("queued", "accepted")),
        ))).all()}
        events = await work.latest_recovery_events([
            task.id for task in tasks if task.status == TaskStatus.ACTIVE.value and task.claimed_by is None
            and task.id not in running and task.id not in assignments
        ])
        result = []
        for task in tasks:
            assignment = assignments.get(task.id)
            live = assignment is not None or task.id in running or task.claimed_by is not None
            handoff = None
            if task.status == TaskStatus.RESOLVED.value:
                stage = "recovery_required" if live else "verification_required"
            elif assignment is not None and assignment.state == "queued":
                blockers = await work._start_blockers(
                    task, assignment, now, rework_read=read, effective_deferred=False,
                )
                stage = "assigned_waiting" if blockers else "start_ready"
            elif task.id in running or (assignment is not None and assignment.state == "accepted") or (
                task.claimed_by is not None and task.claim_expires_at is not None and as_utc(task.claim_expires_at) > now
            ):
                stage = "executing"
            elif task.status == TaskStatus.ACTIVE.value:
                pending, handoff = await work.recovery_signal(task, events.get(task.id), queued=[], now=now, read=read)
                stage = "recovery_required" if live or pending or handoff is not None else "active_outside_run"
            else:
                try:
                    tags = json.loads(task.tags) if task.tags else []
                except (json.JSONDecodeError, TypeError):
                    tags = []
                readiness = evaluate_agent_readiness(
                    task, tags=tags, children=task.children, dependencies=task.dependencies,
                    capability_slugs=self.tasks.agent_capability_slugs, effective_deferred=False, now=now,
                )
                stage = "ready_to_assign" if readiness.definition_ready else "needs_definition"
            result.append(_ColumnTask(task.id, task.priority, stage, flags[task.id], handoff))
        return result

    async def _responses(self, entries: list[_ColumnTask], models: dict[int, Task]) -> list[TaskResponse]:
        from app.services.delivery_merge_gate import merge_hold

        if not models:
            return []
        ids = list(models)
        with internal_authority(self.db):
            with_delivery = set((await self.db.scalars(
                select(DeliveryDependency.task_id).where(DeliveryDependency.task_id.in_(ids))
            )).all())
            with_delivery.update((await self.db.scalars(
                select(TaskDependency.task_id).join(Task, Task.id == TaskDependency.task_id)
                .join(Iteration, Iteration.id == Task.iteration_id)
                .where(TaskDependency.task_id.in_(ids), Iteration.require_merged_prerequisites.is_(True))
            )).all())
        responses = []
        for entry in entries:
            task = models.get(entry.id)
            if task is None:
                continue
            response = self.tasks.task_to_response(task, effective_flags=entry.flags)
            if task.id in with_delivery:
                response.delivery_holds = await DeliveryDependencyService(self.db).holds(task.id)
            if task.status == TaskStatus.RESOLVED.value:
                response.merge_hold = await merge_hold(self.db, task)
            if entry.stage == "recovery_required":
                response = AgentPipelineRecoveryTask(**response.model_dump(), rework_handoff=entry.handoff)
            responses.append(response)
        from app.services import task_approval_service
        await task_approval_service.annotate(self.db, responses)
        return responses
