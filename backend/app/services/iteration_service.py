"""Iteration service with business logic."""

from app.utils.not_found import NotFoundError
from app.commands import atomic_command, commit_or_flush, lock_planning, schedule_input_command
import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Optional, Sequence

from sqlalchemy import and_, case, exists, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, selectinload
from app.models.calendar import Calendar
from app.services.calendar_rules import AnnualCalendars

from app.models.iteration import Iteration
from app.models.project import Project, ProjectMilestone
from app.models.task import Task, TaskStatus as TaskStatusModel
from app.models.team_member import TeamMember
from app.query_limits import (
    CollectionLimitExceededError,
    MAX_ITERATION_LIST_ITEMS,
    MAX_ITERATION_TREE_TASKS,
)
from app.schemas.iteration import (
    IterationClosure,
    IterationCreate,
    IterationPlanningReadinessSummary,
    IterationProjectSummary,
    IterationResponse,
    IterationSeriesCreate,
    IterationSummary,
    IterationUpdate,
    ReleasedHoursRow,
)
from app.services.calendar_service import CalendarService

MAX_SERIES_ITERATIONS = 100
# The readiness response lists at most this many tasks that wait for an owner's approval; the count is complete.
MAX_OWNER_APPROVAL_WAITS = 20


@dataclass(frozen=True)
class IterationSeriesItem:
    """Computed iteration row for a series create request."""
    name: str
    start_date: date
    end_date: date


def stored_released_hours(iteration: Iteration) -> float | None:
    """The one source of released hours for both iteration reads: the value recorded at the close.

    Null while the iteration is open. On a closed iteration a null value is unknown, not zero.
    """
    return iteration.released_hours if iteration.closed_on is not None else None


class IterationService:
    """Service for iteration operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    def _response_project(
        self,
        iteration: Iteration,
    ) -> Optional[IterationProjectSummary]:
        """Return compact project scope data for iteration responses."""
        if iteration.project is None:
            return None
        return IterationProjectSummary.model_validate(iteration.project)

    def to_response(self, iteration: Iteration) -> IterationResponse:
        """Build a public iteration response with computed calendar days."""
        calendar_service = CalendarService(self.db)
        working_days_info = calendar_service.calculate_working_days(
            AnnualCalendars.for_iteration(iteration), iteration.start_date, iteration.end_date
        )
        return IterationResponse(
            id=iteration.id,
            revision=iteration.revision,
            name=iteration.name,
            calendar_id=iteration.calendar_id,
            additional_calendar_ids=[item.id for item in iteration.additional_calendars],
            missing_calendar_years=working_days_info.missing_calendar_years,
            nominal_day_hours=iteration.calendar.nominal_day_hours,
            project_id=iteration.project_id,
            project=self._response_project(iteration),
            start_date=iteration.start_date,
            end_date=iteration.end_date,
            closed_on=iteration.closed_on,
            manager_email=iteration.manager_email,
            require_merged_prerequisites=iteration.require_merged_prerequisites,
            prerequisite_repository=iteration.prerequisite_repository,
            prerequisite_branch=iteration.prerequisite_branch,
            working_days=working_days_info.working_days,
            released_hours=stored_released_hours(iteration),
        )

    async def _project_exists(self, project_id: int) -> bool:
        """Return whether a project exists without loading the full project graph."""
        result = await self.db.execute(
            select(Project.id).where(Project.id == project_id)
        )
        return result.scalar_one_or_none() is not None

    async def _require_project_exists(self, project_id: Optional[int]) -> None:
        """Validate an optional iteration project scope."""
        if project_id is not None and not await self._project_exists(project_id):
            raise NotFoundError(f"Project with id {project_id} not found")

    async def _calendar_for_create(
        self,
        calendar_id: Optional[int],
        *,
        commit: bool = True,
    ) -> Calendar:
        """Return the selected primary calendar for an iteration."""
        calendar_service = CalendarService(self.db)
        if calendar_id is None:
            default_calendar = await calendar_service.get_or_create_default(
                commit=commit
            )
            return default_calendar

        calendar = await calendar_service.get_by_id(calendar_id)
        if calendar is None:
            raise NotFoundError(f"Calendar with id {calendar_id} not found")
        return calendar

    async def changed_calendar_selection(self, iteration: Iteration, data: IterationUpdate):
        """Resolve the same proposed selection for the reservation and the update."""
        fields = data.model_fields_set
        primary = (await self._calendar_for_create(data.calendar_id, commit=False)
                   if "calendar_id" in fields else iteration.calendar)
        identifiers = (data.additional_calendar_ids if "additional_calendar_ids" in fields
                       else [row.id for row in iteration.additional_calendars])
        if identifiers is None:
            raise ValueError("Use an empty list to clear additional annual calendars")
        return primary, await CalendarService(self.db).selected_years(primary, identifiers)

    def _validate_date_range(self, start_date: date, end_date: date) -> None:
        """Reject inverted iteration periods."""
        if start_date > end_date:
            raise ValueError("start_date must be before or equal to end_date")

    def _series_name(self, base_name: str, index: int) -> str:
        """Increment a trailing number, or append a sequence number."""
        cleaned = base_name.strip()
        match = re.match(r"^(.*?)(\d+)$", cleaned)
        if match:
            prefix, number = match.groups()
            width = len(number)
            return f"{prefix}{int(number) + index:0{width}d}"
        return f"{cleaned} {index + 1}"

    def _series_items(self, data: IterationSeriesCreate) -> list[IterationSeriesItem]:
        """Compute all rows for a back-to-back iteration series before writing."""
        if not data.base_name.strip():
            raise ValueError("base_name is required")

        items: list[IterationSeriesItem] = []
        current_start = data.start_date

        if data.stop.mode == "count":
            total = data.stop.count or 0
            for index in range(total):
                current_end = current_start + timedelta(days=data.duration_days - 1)
                items.append(
                    IterationSeriesItem(
                        name=self._series_name(data.base_name, index),
                        start_date=current_start,
                        end_date=current_end,
                    )
                )
                current_start = current_end + timedelta(days=1)
            return items

        until_date = data.stop.until_date
        if until_date is None:
            raise ValueError("until_date is required when mode is 'until_date'")
        if until_date < data.start_date:
            raise ValueError("until_date must be on or after start_date")

        while current_start <= until_date:
            if len(items) >= MAX_SERIES_ITERATIONS:
                raise ValueError(
                    f"Iteration series cannot create more than {MAX_SERIES_ITERATIONS} iterations"
                )
            current_end = current_start + timedelta(days=data.duration_days - 1)
            items.append(
                IterationSeriesItem(
                    name=self._series_name(data.base_name, len(items)),
                    start_date=current_start,
                    end_date=current_end,
                )
            )
            current_start = current_end + timedelta(days=1)

        return items

    async def _milestone_matches_project(
        self,
        milestone_id: Optional[int],
        project_id: int,
    ) -> bool:
        """Return whether a milestone belongs to a project."""
        if milestone_id is None:
            return True
        result = await self.db.execute(
            select(ProjectMilestone.project_id).where(ProjectMilestone.id == milestone_id)
        )
        return result.scalar_one_or_none() == project_id

    async def _reconcile_tasks_for_project_scope(
        self,
        iteration: Iteration,
        new_project_id: Optional[int],
    ) -> None:
        """Apply or validate task project links when iteration scope changes."""
        if new_project_id is None:
            return

        result = await self.db.execute(
            select(Task)
            .where(Task.iteration_id == iteration.id)
            .order_by(Task.id.asc())
            .limit(MAX_ITERATION_TREE_TASKS + 1)
        )
        tasks = list(result.scalars().all())
        if len(tasks) > MAX_ITERATION_TREE_TASKS:
            raise CollectionLimitExceededError(
                "iteration project-scope update",
                MAX_ITERATION_TREE_TASKS,
            )
        tasks_to_update: list[Task] = []
        old_project_id = iteration.project_id

        for task in tasks:
            if task.project_id == new_project_id:
                if not await self._milestone_matches_project(task.milestone_id, new_project_id):
                    raise ValueError(
                        f"Task {task.id} milestone must belong to the scoped iteration project."
                    )
                continue

            can_rewrite = task.project_id is None or (
                old_project_id is not None and task.project_id == old_project_id
            )
            if not can_rewrite:
                raise ValueError(
                    f"Cannot scope iteration to project {new_project_id}; "
                    f"task {task.id} is linked to project {task.project_id}."
                )

            if not await self._milestone_matches_project(task.milestone_id, new_project_id):
                raise ValueError(
                    f"Task {task.id} milestone must belong to the scoped iteration project."
                )
            tasks_to_update.append(task)

        if not tasks_to_update:
            return

        from app.services.snapshot_service import SnapshotService
        from app.services.task_service import TaskService

        await SnapshotService(self.db).create_snapshot(
            iteration.id,
            "before_update_iteration_project_scope",
        )
        task_service = TaskService(self.db)
        for task in tasks_to_update:
            from app.services.operating_teams import clear_planned_choice, require_assignee
            from app.services.task_domain_service import require_owner
            await require_assignee(self.db, new_project_id, task.assignee_id)
            await require_owner(self.db, task.owner_profile_id, new_project_id)
            clear_planned_choice(task)
            old_project_id = task.project_id
            task.project_id = new_project_id
            task.version += 1
            await task_service.record_task_event(
                task.id,
                "task_updated",
                {
                    "changes": {
                        "project_id": {
                            "old": old_project_id,
                            "new": new_project_id,
                        }
                    },
                    "version": task.version,
                    "iteration_project_scope_update": True,
                },
            )

    async def get_all(self) -> Sequence[Iteration]:
        """Preserve the small-workspace list contract and refuse overflow."""
        result = await self.db.execute(
            select(Iteration)
            .options(
                selectinload(Iteration.calendar),
                selectinload(Iteration.project),
            )
            .order_by(Iteration.start_date.desc(), Iteration.id.desc())
            .limit(MAX_ITERATION_LIST_ITEMS + 1)
        )
        iterations = list(result.scalars().all())
        if len(iterations) > MAX_ITERATION_LIST_ITEMS:
            raise CollectionLimitExceededError(
                "iteration list",
                MAX_ITERATION_LIST_ITEMS,
            )
        return iterations

    async def get_page(
        self,
        *,
        limit: int,
        cursor_start_date: date | None = None,
        cursor_id: int | None = None,
    ) -> Sequence[Iteration]:
        """Return one stable keyset page in newest-first order."""

        if not 1 <= limit <= MAX_ITERATION_LIST_ITEMS:
            raise ValueError(
                f"limit must be between 1 and {MAX_ITERATION_LIST_ITEMS}"
            )
        if (cursor_start_date is None) != (cursor_id is None):
            raise ValueError("cursor_start_date and cursor_id must be provided together")

        query = (
            select(Iteration)
            .options(
                selectinload(Iteration.calendar),
                selectinload(Iteration.project),
            )
            .order_by(Iteration.start_date.desc(), Iteration.id.desc())
            .limit(limit)
        )
        if cursor_start_date is not None and cursor_id is not None:
            query = query.where(
                or_(
                    Iteration.start_date < cursor_start_date,
                    (
                        (Iteration.start_date == cursor_start_date)
                        & (Iteration.id < cursor_id)
                    ),
                )
            )
        result = await self.db.execute(query)
        return result.scalars().all()

    async def id_page(self, *, limit=100, after_id=0, upper_id=None):
        from app.services.bounded_scope_reads import scope_page
        return await scope_page(self.db, Iteration, select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)), limit=limit, after_id=after_id, upper_id=upper_id)

    async def get_by_id(self, iteration_id: int, *, refresh: bool = False) -> Iteration | None:
        """Get iteration by ID with related data."""
        result = await self.db.execute(
            select(Iteration)
            .options(
                selectinload(Iteration.calendar),
                selectinload(Iteration.project),
            )
            .where(Iteration.id == iteration_id)
            .execution_options(populate_existing=refresh)
        )
        return result.scalar_one_or_none()

    @atomic_command
    async def create(self, data: IterationCreate, *, commit: bool = True) -> Iteration:
        """Create an iteration, optionally leaving commit ownership to the caller."""
        self._validate_date_range(data.start_date, data.end_date)
        if data.additional_calendar_ids:
            await lock_planning(self.db)
        await self._require_project_exists(data.project_id)
        calendar = await self._calendar_for_create(
            data.calendar_id,
            commit=commit,
        )
        iteration = Iteration(
            name=data.name,
            calendar=calendar,
            additional_calendars=await CalendarService(self.db).selected_years(calendar, data.additional_calendar_ids),
            project_id=data.project_id,
            start_date=data.start_date,
            end_date=data.end_date,
            manager_email=data.manager_email,
            require_merged_prerequisites=data.require_merged_prerequisites,
            prerequisite_repository=data.prerequisite_repository,
            prerequisite_branch=data.prerequisite_branch,
        )
        self.db.add(iteration)
        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(iteration)
        created = await self.get_by_id(iteration.id)
        if created is None:
            raise RuntimeError("Created iteration could not be reloaded")
        return created

    @atomic_command
    async def create_series(self, data: IterationSeriesCreate) -> list[Iteration]:
        """Create multiple back-to-back iterations as one operation."""
        items = self._series_items(data)
        if not items:
            raise ValueError("Iteration series must create at least one iteration")

        await self._require_project_exists(data.project_id)
        if data.additional_calendar_ids:
            await lock_planning(self.db)
        calendar = await self._calendar_for_create(data.calendar_id)
        additional = await CalendarService(self.db).selected_years(calendar, data.additional_calendar_ids)

        iterations = [
            Iteration(
                name=item.name,
                calendar=calendar,
                additional_calendars=additional,
                project_id=data.project_id,
                start_date=item.start_date,
                end_date=item.end_date,
                manager_email=data.manager_email,
            )
            for item in items
        ]
        self.db.add_all(iterations)
        try:
            await commit_or_flush(self.db)
        except Exception:
            await self.db.rollback()
            raise

        created: list[Iteration] = []
        for iteration in iterations:
            await self.db.refresh(iteration)
            reloaded = await self.get_by_id(iteration.id)
            if reloaded is None:
                raise RuntimeError("Created iteration could not be reloaded")
            created.append(reloaded)
        return created

    async def closure_status(self, iteration: Iteration, included=None) -> IterationClosure:
        from app.config import get_settings
        from app.services.work_metrics import included_work_ids

        authority = self.db.info.get("authority")
        can_manage = (authority.allows(iteration.project_id, "manage") if authority
                      else get_settings().workchord_auth_mode == "trusted_local")
        blockers = {}
        rows = []
        if iteration.closed_on is None:
            if included is None:
                included = await included_work_ids(self.db, {iteration.id})
            blockers = dict((await self.db.execute(select(Task.status, func.count())
                .where(Task.id.in_(included), Task.status != "closed").group_by(Task.status))).all())
        else:
            # Computed on read from the rows as they are now; released_hours stays the value recorded at the close.
            _, rows = await self._released_hours(iteration, iteration.closed_on)
        return IterationClosure(revision=iteration.revision, can_manage=can_manage,
            blocking_tasks=blockers, closed_on=iteration.closed_on, released_hours=stored_released_hours(iteration),
            released_hours_by_row=rows)

    async def _released_hours(self, iteration: Iteration, effective: date) -> tuple[float | None, list[ReleasedHoursRow]]:
        """Booked person-hours on released dates, after absences and dated adjustments, in total and per row.

        The released dates run from the closing date (or the start, if later) to the planned end date.
        Each row contributes its calendar hours on those dates times its effective percentage on each
        date: a row at 0%, or with a dated adjustment to 0% on those dates, releases nothing. A close
        after the planned end date releases 0.0. A row whose calendar misses a year on those dates has
        unknown hours (None), and then the total is unknown too. The total is the sum of the rounded
        row values, so the rows add up to it.
        """
        from app.services.capacity_adjustments import load_dated_availability
        from app.services.capacity_service import CapacityService
        from app.services.team_service import TeamService

        start = max(effective, iteration.start_date)
        members = await TeamService(self.db).get_by_iteration(iteration.id)
        if start > iteration.end_date:
            return 0.0, [ReleasedHoursRow(team_member_id=member.id, row_name=member.name, hours=0.0)
                         for member in members]
        capacity = CapacityService(self.db)
        dated = await load_dated_availability(self.db, [member.id for member in members])
        rows = []
        for member in members:
            coverage = await capacity.coverage_for(member)
            hours = None
            if not coverage.missing_years(start, iteration.end_date):
                absences = await capacity.absence_ranges(member)
                hours = round(sum(rule.hours(day) * dated.percent(member, day) / 100
                                  for day, rule in coverage.dated_rules(start, iteration.end_date)
                                  if not any(first <= day <= last for first, last in absences)), 4)
            rows.append(ReleasedHoursRow(team_member_id=member.id, row_name=member.name, hours=hours))
        if any(row.hours is None for row in rows):
            return None, rows
        return round(sum(row.hours for row in rows), 4), rows

    @atomic_command
    async def close(self, iteration_id: int) -> IterationClosure:
        from uuid import uuid4
        from app.authority import require_project
        from app.commands import PlanningConflict, lock_iterations
        from app.models.identity import CommandAudit
        from app.services.planning_input_context import PlanningInputUnavailable
        from app.services.work_metrics import working_today

        await lock_planning(self.db, observe_only=True)
        iteration = await self.get_by_id(iteration_id, refresh=True)
        if iteration is None:
            raise PlanningInputUnavailable("Iteration not found or inaccessible")
        require_project(self.db, iteration.project_id, "manage")
        if iteration.closed_on is not None:
            return await self.closure_status(iteration)
        await lock_iterations(self.db, [iteration_id], require_expected=True)
        status = await self.closure_status(iteration)
        if status.blocking_tasks:
            raise PlanningConflict("iteration_unfinished", "Close or cancel the remaining leaf tasks before closing this iteration.")
        effective = working_today(iteration.working_timezone)
        iteration.released_hours, _ = await self._released_hours(iteration, effective)
        iteration.closed_on = effective
        authority = self.db.info.get("authority")
        self.db.add(CommandAudit(action="iteration_closed", project_id=iteration.project_id,
            principal_id=getattr(authority, "principal_id", None), source=getattr(authority, "source", "local"),
            correlation_id=getattr(authority, "correlation_id", None) or uuid4().hex,
            details={"iteration_id": iteration_id, "closed_on": effective.isoformat(),
                     "planned_end_date": iteration.end_date.isoformat(), "released_hours": iteration.released_hours}))
        await self.db.flush()
        return await self.closure_status(iteration)

    @schedule_input_command("iteration")
    async def update(
        self,
        iteration_id: int,
        data: IterationUpdate,
        *,
        commit: bool = True,
    ) -> Iteration | None:
        """Update an iteration, optionally leaving commit ownership to the caller."""
        iteration = await self.get_by_id(iteration_id)
        if not iteration:
            return None

        update_data = data.model_dump(exclude_unset=True, exclude={"expected_revisions"})
        next_start = update_data.get("start_date", iteration.start_date)
        next_end = update_data.get("end_date", iteration.end_date)
        self._validate_date_range(next_start, next_end)
        if "project_id" in update_data:
            await self._require_project_exists(update_data["project_id"])
            if update_data["project_id"] != iteration.project_id:
                await self._reconcile_tasks_for_project_scope(
                    iteration,
                    update_data["project_id"],
                )
        if "calendar_id" in update_data or "additional_calendar_ids" in update_data:
            calendar, additional = await self.changed_calendar_selection(iteration, data)
            update_data.pop("additional_calendar_ids", None)
            iteration.additional_calendars = additional
            if "calendar_id" in update_data:
                update_data["calendar_id"] = calendar.id
                iteration.calendar = calendar
        for field, value in update_data.items():
            setattr(iteration, field, value)

        if "calendar_id" in update_data:
            from app.services.task_domain_service import nominal_day_hours, refresh_nominal_day_hours
            await refresh_nominal_day_hours(self.db, [iteration_id], await nominal_day_hours(self.db, iteration_id))

        if commit:
            await commit_or_flush(self.db)
        else:
            await self.db.flush()
        await self.db.refresh(iteration)
        return await self.get_by_id(iteration_id)

    @schedule_input_command("iteration")
    async def delete(self, iteration_id: int) -> bool:
        """Delete an iteration."""
        iteration = await self.get_by_id(iteration_id)
        if not iteration:
            return False

        from app.services.task_postponement_service import require_unreferenced as require_unawaited
        await require_unawaited(self.db, task_ids=(await self.db.scalars(select(Task.id).where(Task.iteration_id == iteration_id))).all())
        await self.db.delete(iteration)
        await commit_or_flush(self.db)
        return True

    async def get_summary(self, iteration_id: int) -> IterationSummary | None:
        """Get iteration summary with statistics."""
        iteration = await self.get_by_id(iteration_id)
        if not iteration:
            return None

        # Calculate working days
        calendar_service = CalendarService(self.db)
        working_days_info = calendar_service.calculate_working_days(
            AnnualCalendars.for_iteration(iteration), iteration.start_date, iteration.end_date
        )

        from app.services.work_metrics import aggregate_metrics
        metrics = await aggregate_metrics(self.db, iteration_id=iteration_id)
        total_tasks = metrics["total_tasks"]
        completed_tasks = metrics["implemented_tasks"]
        total_effort_days = metrics["total_effort_days"]

        # Calculate team capacity
        team_capacity = await self._calculate_team_capacity(iteration)

        overdue_count = metrics["overdue_tasks"]

        from app.schemas.work_metrics import WorkMetricSummary
        return IterationSummary(
            **{key: metrics[key] for key in WorkMetricSummary.model_fields if key in metrics},
            id=iteration.id,
            name=iteration.name,
            project_id=iteration.project_id,
            project=self._response_project(iteration),
            start_date=iteration.start_date,
            end_date=iteration.end_date,
            working_days=working_days_info.working_days,
            missing_calendar_years=working_days_info.missing_calendar_years,
            total_tasks=total_tasks,
            completed_tasks=completed_tasks,
            total_effort_days=total_effort_days,
            team_capacity_days=team_capacity,
            overdue_tasks_count=overdue_count,
            status_counts=metrics["status_counts"],
            blocked_tasks=metrics["blocked_tasks"],
            remaining_effort_days=metrics["remaining_effort_days"],
            scheduled_finish=metrics["task_end_date"],
            remaining_working_days=self._remaining_working_days(iteration, calendar_service),
        )

    @staticmethod
    def _remaining_working_days(iteration, calendar_service):
        """Working days left from today (in the iteration's zone) to its end: all of them before it starts, 0 after it ends."""
        from app.services.work_metrics import working_today
        today = working_today(iteration.working_timezone)
        if iteration.closed_on is not None or today > iteration.end_date:
            return 0
        start = max(today, iteration.start_date)
        return calendar_service.calculate_working_days(AnnualCalendars.for_iteration(iteration), start, iteration.end_date).working_days

    async def get_planning_readiness_summary(
        self,
        iteration_id: int,
    ) -> IterationPlanningReadinessSummary | None:
        """Return bounded aggregate planning inputs without loading task graphs."""
        iteration = await self.get_by_id(iteration_id)
        if not iteration:
            return None

        from app.services.work_metrics import CURRENT_EFFORT_EXCLUDED_STATUSES, included_work_ids, working_today
        today = working_today(iteration.working_timezone)

        included = await included_work_ids(self.db, {iteration_id})
        child_task = aliased(Task)
        is_planning_leaf = and_(
            Task.iteration_id == iteration_id,
            Task.id.in_(included),
            ~exists(select(child_task.id).where(child_task.parent_id == Task.id)),
        )
        # One rule with the task filters (app.services.planning_issues): only planned,
        # non-deferred leaves are scheduling gaps, and agent-held work is not unassigned.
        from app.models.agent import AgentTaskAssignment
        from app.services.planning_issues import LIVE_EXECUTION_ASSIGNMENT_STATES, PLANNING_ISSUE_STATUS
        is_gap_candidate = and_(Task.status == PLANNING_ISSUE_STATUS, Task.is_deferred.is_(False))
        agent_working = exists(select(AgentTaskAssignment.id).where(
            AgentTaskAssignment.task_id == Task.id,
            AgentTaskAssignment.purpose == "execution",
            AgentTaskAssignment.state.in_(LIVE_EXECUTION_ASSIGNMENT_STATES),
        ))
        # Postponed work keeps its last dates as history: it is no date risk and plans no hours.
        holds_schedule = Task.status != TaskStatusModel.POSTPONED.value
        task_row = (
            await self.db.execute(
                select(
                    # Only work that holds a schedule makes "the schedule is built" true.
                    func.coalesce(func.sum(case((holds_schedule, 1), else_=0)), 0),
                    func.coalesce(
                        func.sum(case((and_(is_gap_candidate, Task.assignee_id.is_(None), ~agent_working), 1), else_=0)),
                        0,
                    ),
                    func.coalesce(
                        func.sum(case((and_(is_gap_candidate, or_(Task.effort_hours.is_(None), Task.effort_hours <= 0)), 1), else_=0)),
                        0,
                    ),
                    func.coalesce(
                        func.sum(
                            case(
                                (
                                    and_(is_gap_candidate, or_(
                                        or_(Task.effort_hours.is_(None), Task.effort_hours <= 0),
                                        Task.start_date.is_(None),
                                        Task.end_date.is_(None),
                                        Task.start_date > Task.end_date,
                                        Task.start_date < today,
                                        Task.start_date < iteration.start_date,
                                        Task.end_date > iteration.end_date,
                                    )),
                                    1,
                                ),
                                else_=0,
                            )
                        ),
                        0,
                    ),
                    func.coalesce(
                        func.sum(
                            case(
                                (
                                    and_(holds_schedule, or_(
                                        Task.start_date < iteration.start_date,
                                        Task.end_date > iteration.end_date,
                                        and_(
                                            Task.status == TaskStatusModel.PLANNED.value,
                                            Task.start_date < today,
                                        ),
                                        Task.start_date < Task.min_start_date,
                                        Task.end_date > Task.max_end_date,
                                    )),
                                    1,
                                ),
                                else_=0,
                            )
                        ),
                        0,
                    ),
                    func.coalesce(
                        func.sum(case((and_(is_gap_candidate, Task.assignee_id.is_(None), agent_working), 1), else_=0)),
                        0,
                    ),
                    func.coalesce(func.sum(case((holds_schedule, Task.effort_hours), else_=0)), 0),
                ).where(is_planning_leaf)
            )
        ).one()
        task_count = int(task_row[0])
        unscheduled_count = int(task_row[3])

        from app.services.team_service import TeamService
        members = await TeamService(self.db).get_by_iteration(iteration_id)
        capacities = {member.id: await TeamService(self.db).calculate_capacity(member.id) for member in members}
        # Retain delivery totals while measuring overload against current commitments.
        member_effort = (await self.db.execute(select(
            Task.assignee_id, func.sum(Task.effort_hours),
            func.sum(case((Task.status.notin_(CURRENT_EFFORT_EXCLUDED_STATUSES), Task.effort_hours), else_=0)),
        ).where(is_planning_leaf, holds_schedule, Task.assignee_id.is_not(None)).group_by(Task.assignee_id))).all()
        current_hours = {member_id: current or 0 for member_id, _, current in member_effort}
        total_hours = sum(value.hours for value in capacities.values() if value is not None)
        no_capacity = sum(value is None or value.hours <= 0 for value in capacities.values())
        overloaded_count = sum(current_hours.get(member.id, 0) > capacities[member.id].hours
            for member in members if capacities[member.id] is not None)
        from app.services.capacity_service import CapacityService
        capacity_service = CapacityService(self.db)
        shared_issues = await capacity_service.schedule_issues(iteration, members)
        uncertain_count = len(shared_issues)
        from app.services.quota_planning import QUOTA_ISSUE_CODES
        quota_plan = capacity_service.quota_plan
        quota_issues = [issue for issue in shared_issues if issue["code"] in QUOTA_ISSUE_CODES]
        quota_counts = {code: sum(issue["code"] == code for issue in quota_issues) for code in QUOTA_ISSUE_CODES}

        from app.services.plan_checkpoints import PLAN_CHECKPOINT_IDS, plan_checkpoints
        from app.models.team_member import TeamMember, TeamMemberProfile
        # A count only: a project-scoped reader may lack profile reads but sees the same number of rows.
        from app.authority import internal_authority
        with internal_authority(self.db):
            agent_rows = int(await self.db.scalar(
                select(func.count(TeamMember.id))
                .join(TeamMemberProfile, TeamMemberProfile.id == TeamMember.profile_id)
                .where(TeamMember.iteration_id == iteration_id, TeamMemberProfile.profile_kind == "agent")
            ) or 0)
        from app.services.dependency_order import inverted_saved_dependencies
        inverted = await inverted_saved_dependencies(self.db, iteration_id)
        from app.services.agent_definition_gaps import agent_definition_gaps
        definition_gap_count, definition_gaps = await agent_definition_gaps(self.db, iteration_id, included)
        dispatch_team, undispatchable = await self._undispatchable_agent_rows(iteration_id, is_planning_leaf)
        approval_wait_count, approval_waits = await self._owner_approval_waits(and_(is_planning_leaf, is_gap_candidate))
        inputs = dict(
            team_member_count=len(members),
            team_members_no_capacity=no_capacity,
            task_count=task_count,
            tasks_without_assignee=int(task_row[1]),
            tasks_without_effort=int(task_row[2]),
            tasks_agent_without_capacity=int(task_row[5]),
            tasks_agent_definition_gaps=definition_gap_count,
            has_schedule=task_count > 0 and unscheduled_count == 0,
            risk_count=int(task_row[4]) + overloaded_count + uncertain_count,
        )
        missing_years = AnnualCalendars.for_iteration(iteration).missing_years(iteration.start_date, iteration.end_date)
        checkpoints = plan_checkpoints(
            **inputs,
            calendar_covers_iteration=not missing_years,
            inverted_dependency_count=len(inverted),
            agent_rows_undispatchable=len(undispatchable),
            supplier_quota_counts=quota_counts,
            tasks_waiting_on_owner_approval=approval_wait_count,
        )
        summary = IterationPlanningReadinessSummary(
            closure=await self.closure_status(iteration, included),
            iteration_id=iteration_id,
            calendar_name=iteration.calendar.name,
            missing_calendar_years=missing_years,
            additional_calendar_ids=[row.id for row in iteration.additional_calendars],
            team_agent_count=agent_rows,
            team_capacity_hours=round(total_hours, 2),
            planned_hours=round(float(task_row[6] or 0), 2),
            assigned_hours=round(float(sum(planned or 0 for _, planned, _ in member_effort)), 2),
            inverted_dependencies=inverted,
            agent_definition_blockers=definition_gaps,
            agent_rows_undispatchable=len(undispatchable),
            undispatchable_agent_rows=undispatchable,
            dispatch_team_key=dispatch_team.topology_key,
            tasks_waiting_on_owner_approval=approval_wait_count,
            owner_approval_waits=approval_waits,
            quota_utilization=quota_plan.utilization,
            supplier_quota_issues=quota_issues,
            checkpoints=checkpoints,
            checkpoints_done=sum(item["state"] == "done" for item in checkpoints),
            checkpoints_total=len(PLAN_CHECKPOINT_IDS),
            **inputs,
        )
        from app.services.quota_review import current_review
        summary.quota_review = await current_review(self.db, summary, quota_plan.review_weights)
        return summary

    async def _owner_approval_waits(self, is_planned_leaf):
        """Count the planned leaves whose start waits for an owner's approval, with a bounded list."""
        from app.schemas.iteration import TaskOwnerApprovalWait
        from app.services.task_approval_service import waits_for
        titles = dict((await self.db.execute(select(Task.id, Task.title).where(is_planned_leaf))).all())
        waits = await waits_for(self.db, titles)

        def order(task_id):
            # A prerequisite the reader cannot read has no status here, so it never sorts by a hidden fact.
            due = any(gate.status in {None, "resolved", "closed"} for gate in waits[task_id].gates)
            return not due, task_id

        return len(waits), [TaskOwnerApprovalWait(task_id=task_id, task_title=titles[task_id], wait=waits[task_id])
                            for task_id in sorted(waits, key=order)[:MAX_OWNER_APPROVAL_WAITS]]

    async def _undispatchable_agent_rows(self, iteration_id: int, is_planning_leaf):
        """Agent rows carrying open, non-deferred leaf work that no agent can be dispatched for.

        Judged for the reading PM's team, or any team for other readers (``agent_dispatchability``).
        """
        from app.schemas.iteration import UndispatchableAgentRow
        from app.services.agent_dispatchability import agent_row_dispatchability, requesting_dispatch_team
        from app.services.work_metrics import CURRENT_EFFORT_EXCLUDED_STATUSES
        open_work = dict((await self.db.execute(
            select(Task.assignee_id, func.count(Task.id))
            .where(
                is_planning_leaf,
                Task.assignee_id.is_not(None),
                Task.is_deferred.is_(False),
                Task.status.notin_(CURRENT_EFFORT_EXCLUDED_STATUSES),
            )
            .group_by(Task.assignee_id)
        )).all())
        team = await requesting_dispatch_team(self.db)
        if not open_work:
            return team, []
        rows = await agent_row_dispatchability(self.db, iteration_id, team=team, team_member_ids=open_work)
        flagged = [row for row in rows.values() if not row.dispatchable]
        from app.models.team_member import TeamMemberProfile
        # Profile names under the reader's own scope: a project-scoped reader gets the row names only.
        visible = set((await self.db.scalars(select(TeamMemberProfile.id).where(
            TeamMemberProfile.id.in_({row.profile_id for row in flagged})))).all()) if flagged else set()
        return team, [
            UndispatchableAgentRow(
                team_member_id=row.team_member_id, row_name=row.row_name, profile_id=row.profile_id,
                profile_name=row.profile_name if row.profile_id in visible else None,
                reason=row.profile.reason, open_task_count=int(open_work[row.team_member_id]),
            )
            for row in flagged
        ]

    async def _calculate_team_capacity(self, iteration: Iteration) -> float:
        """Calculate total team capacity for iteration."""
        from app.services.capacity_service import CapacityService
        from app.services.team_service import TeamService
        total = 0.0
        for member in await TeamService(self.db).get_by_iteration(iteration.id):
            capacity = await TeamService(self.db).calculate_capacity(member.id)
            calendar = await CapacityService(self.db).calendar_for(member)
            if capacity:
                total += capacity.hours / calendar.nominal_day_hours
        return round(total, 2)
