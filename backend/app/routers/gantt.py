"""Gantt API router."""
from app.commands import command_transaction, lock_iterations
from typing import Annotated, Optional
import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.task import Task
from app.schemas.gantt import (
    GanttResponse, GanttTask, GanttAssignee, GanttMilestone, ScheduleResult,
    SchedulePreviewRequest, SchedulePreviewResponse, WorkloadIssue, SchedulingDecision
)
from app.schemas.gantt import ScheduleApplyRequest
from app.schemas.iteration import IterationProjectSummary, IterationResponse
from app.services.scheduler_service import RebaselineReasonTooShort, SchedulerService
from app.services.iteration_service import IterationService, stored_released_hours
from app.services.task_service import TaskService
from app.services.calendar_service import CalendarService
from app.services.calendar_rules import AnnualCalendars
from sqlalchemy.orm import attributes
from datetime import date

router = APIRouter()


async def get_scheduler_service(db: Annotated[AsyncSession, Depends(get_db, scope="function")]) -> SchedulerService:
    """Dependency for scheduler service."""
    return SchedulerService(db)


@router.post("/iterations/{iteration_id}/schedule", response_model=ScheduleResult)
async def schedule_iteration(
    iteration_id: int,
    service: Annotated[SchedulerService, Depends(get_scheduler_service)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    data: ScheduleApplyRequest | None = None,
):
    """Run automatic scheduling for an iteration."""
    iteration_service = IterationService(db)
    iteration = await iteration_service.get_by_id(iteration_id)

    if not iteration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )

    try:
        return await service.schedule_iteration(iteration_id, expected_revision=data.expected_revision if data else None,
            expected_planning_revision=data.expected_planning_revision if data else None, commit_baseline=True, rebaseline_reason=data.rebaseline_reason if data else None)
    except RebaselineReasonTooShort as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/iterations/{iteration_id}/schedule/preview", response_model=SchedulePreviewResponse)
async def preview_iteration_schedule(
    iteration_id: int,
    data: SchedulePreviewRequest,
    service: Annotated[SchedulerService, Depends(get_scheduler_service)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
):
    """Dry-run sandbox edits through the real scheduler and roll everything back.

    Applies the submitted task changes (same item shape as batch-update) and
    runs the actual scheduling pass in one transaction, serializes the
    projected Gantt state, then rolls the transaction back. The preview is
    therefore always consistent with what a subsequent batch-update apply
    (which auto-reschedules) will produce.
    """
    from app.routers.tasks import apply_batch_update_items
    from app.services.task_service import TaskVersionConflictError

    iteration_service = IterationService(db)
    task_service = TaskService(db)
    iteration = await iteration_service.get_by_id(iteration_id)
    if not iteration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )

    async with command_transaction(db, mode="preview"):
        try:
            revisions = await lock_iterations(db, [iteration_id], expected={iteration_id: data.expected_revision} if data.expected_revision is not None else None)
            if data.changes:
                await apply_batch_update_items(
                    task_service, iteration_id, iteration.end_date, data.changes
                )

            # The preview reports the commitment check the publish (Apply) makes with the same reason.
            schedule_result = await service.schedule_iteration(iteration_id, commit=False, expected_planning_revision=data.expected_planning_revision,
                                                               check_publish=True, rebaseline_reason=data.rebaseline_reason)

            tasks = await task_service.get_by_iteration(iteration_id)
            gantt_tasks: list[GanttTask] = []
            overdue_ids: list[int] = []
            for task in tasks:
                if task.is_deferred:
                    continue
                gantt_task = _task_to_gantt(task, iteration.end_date, calendar_timezone=iteration.calendar.timezone)
                if gantt_task is None:
                    continue
                gantt_tasks.append(gantt_task)
            overdue_ids = _overdue_task_ids(gantt_tasks)

            return SchedulePreviewResponse(
                input_revision=revisions[iteration_id],
                input_planning_revision=schedule_result.planning_revision,
                tasks=gantt_tasks,
                overdue_task_ids=overdue_ids,
                schedule_result=schedule_result,
            )
        except TaskVersionConflictError as exc:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=exc.detail(),
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc)
            ) from exc

@router.get("/iterations/{iteration_id}/gantt", response_model=GanttResponse)
async def get_gantt_data(
    iteration_id: int,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
):
    """Get Gantt chart data for an iteration.

    Database queries are deliberately sequential because all services share the
    request-scoped ``AsyncSession``. SQLAlchemy does not permit concurrent work
    on one async session. Vacation dates still use O(1) set lookups.
    """
    from app.services.team_service import TeamService
    from datetime import timedelta

    # Initialize services
    iteration_service = IterationService(db)
    task_service = TaskService(db)
    team_service = TeamService(db)

    # Keep request-scoped AsyncSession operations sequential. Running these
    # coroutines concurrently can corrupt session state during connection
    # provisioning and teardown.
    iteration = await iteration_service.get_by_id(iteration_id)
    tasks = await task_service.get_by_iteration(iteration_id)
    team_members = await team_service.get_by_iteration(iteration_id)

    if not iteration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Iteration with id {iteration_id} not found"
        )

    # Read the owning project while the eager-loaded relationship is still fresh;
    # lazy loading would fail inside this async request.
    project_summary = (
        IterationProjectSummary.model_validate(iteration.project)
        if iteration.project is not None
        else None
    )

    # Get calendar info (sync operation, uses cached calendar from iteration)
    calendar_service = CalendarService(db)
    working_days_info = calendar_service.calculate_working_days(
        AnnualCalendars.for_iteration(iteration), iteration.start_date, iteration.end_date
    )

    # Convert to Gantt format
    gantt_tasks = []
    overdue_ids = []

    for task in tasks:
        # Skip deferred tasks - they should not appear on Gantt
        if task.is_deferred:
            continue
        gantt_task = _task_to_gantt(task, iteration.end_date, calendar_timezone=iteration.calendar.timezone)
        if gantt_task is None:
            continue
        gantt_tasks.append(gantt_task)

    overdue_ids = _overdue_task_ids(gantt_tasks)

    from app.services.dependency_order import inverted_saved_dependencies
    inverted = await inverted_saved_dependencies(db, iteration_id)
    inverted_ids = {pair.task_id for pair in inverted}
    pending = list(gantt_tasks)
    while pending:
        node = pending.pop()
        node.has_inverted_dependency = node.id in inverted_ids
        pending.extend(node.children)
    from app.services.accepted_prerequisites import annotate
    await annotate(db, gantt_tasks)

    # Calculate latest task end date (for overdue range)
    latest_task_end = iteration.end_date
    for task in tasks:
        if task.end_date and task.end_date > latest_task_end:
            latest_task_end = task.end_date
        for child in (task.children or []):
            if child.end_date and child.end_date > latest_task_end:
                latest_task_end = child.end_date

    # Build member_vacations dict: member_id -> list of vacation dates
    # OPTIMIZED: Use set comprehension instead of while loop
    member_vacations: dict[int, list] = {}
    for member in team_members:
        vacation_dates: set[date] = set()
        for vacation in member.vacations:
            # Generate date range using set comprehension (O(n) but no loop overhead)
            days_count = (vacation.end_date - vacation.start_date).days + 1
            vacation_dates.update(
                vacation.start_date + timedelta(days=i)
                for i in range(days_count)
                if iteration.start_date <= vacation.start_date + timedelta(days=i) <= latest_task_end
            )
        if vacation_dates:
            member_vacations[member.id] = sorted(vacation_dates)

    return GanttResponse(
        iteration=IterationResponse(
            id=iteration.id,
            revision=iteration.revision,
            name=iteration.name,
            calendar_id=iteration.calendar_id,
            additional_calendar_ids=[row.id for row in iteration.additional_calendars],
            missing_calendar_years=working_days_info.missing_calendar_years,
            project_id=iteration.project_id,
            project=project_summary,
            start_date=iteration.start_date,
            end_date=iteration.end_date,
            require_merged_prerequisites=iteration.require_merged_prerequisites,
            prerequisite_repository=iteration.prerequisite_repository,
            prerequisite_branch=iteration.prerequisite_branch,
            closed_on=iteration.closed_on,
            working_days=working_days_info.working_days,
            released_hours=stored_released_hours(iteration),
        ),
        tasks=gantt_tasks,
        overdue_task_ids=overdue_ids,
        inverted_dependencies=inverted,
        holidays=working_days_info.holidays,
        weekends=working_days_info.weekends,
        member_vacations=member_vacations,
    )


def _overdue_task_ids(tasks):
    """Collect canonical overdue leaves through every level of the returned tree."""
    result, pending = [], list(tasks)
    while pending:
        task = pending.pop()
        if task.is_overdue:
            result.append(task.id)
        pending.extend(task.children)
    return sorted(result)


def _get_calculated_effort(task: Task) -> Optional[float]:
    """Get calculated effort days from the database.

    This value is computed and stored by the scheduler during scheduling.
    If not yet scheduled, returns None.
    """
    # Use the value stored by scheduler, fall back to raw effort if not scheduled
    if task.calculated_effort_days is not None:
        return task.calculated_effort_days
    return None


def _task_to_gantt(
    task: Task,
    iteration_end_date: date,
    issues: Optional[list[WorkloadIssue]] = None,
    decisions: Optional[list[SchedulingDecision]] = None,
    *, calendar_timezone: str = "UTC",
) -> Optional[GanttTask]:
    """Convert Task to GanttTask."""
    if task.is_deferred:
        return None  # Skip deferred tasks

    # Safely check if relationships are loaded
    children_loaded = 'children' in attributes.instance_state(task).dict
    dependencies_loaded = 'dependencies' in attributes.instance_state(task).dict
    assignee_loaded = 'assignee' in attributes.instance_state(task).dict
    milestone_loaded = 'milestone' in attributes.instance_state(task).dict

    loaded_children = task.children if children_loaded else []
    loaded_dependencies = task.dependencies if dependencies_loaded else []
    loaded_assignee = task.assignee if assignee_loaded else None
    loaded_milestone = task.milestone if milestone_loaded else None

    is_composite = bool(task.is_summary) or len(loaded_children) > 0
    from app.services.work_metrics import task_signals
    project = task.__dict__.get("project")
    signals = task_signals(task, iteration_end=iteration_end_date, project_target=project.target_date if project else None,
                           timezone=project.timezone if project else calendar_timezone, composite=is_composite)
    is_overdue = signals.pop("is_overdue")

    # Check if task violates its date constraints
    is_outside_constraints = False
    if task.start_date and task.min_start_date and task.start_date < task.min_start_date:
        is_outside_constraints = True
    if task.end_date and task.max_end_date and task.end_date > task.max_end_date:
        is_outside_constraints = True

    # Assignee for the task itself (show even if composite)
    assignee = None
    if loaded_assignee:
        assignee = GanttAssignee(id=loaded_assignee.id, name=loaded_assignee.name,
                                 kind=loaded_assignee.__dict__.get("assignee_kind"))

    milestone = None
    if loaded_milestone:
        milestone = GanttMilestone(
            id=loaded_milestone.id,
            project_id=loaded_milestone.project_id,
            name=loaded_milestone.name,
            status=loaded_milestone.status,
            target_date=loaded_milestone.target_date,
        )

    # Multiple assignees for composite tasks
    assignees = []
    if is_composite:
        seen_ids = set()
        for child in loaded_children:
            child_state = attributes.instance_state(child)
            child_assignee_loaded = 'assignee' in child_state.dict
            child_assignee = child.assignee if child_assignee_loaded else None
            if child_assignee and child_assignee.id not in seen_ids:
                assignees.append(GanttAssignee(
                    id=child_assignee.id, name=child_assignee.name
                ))
                seen_ids.add(child_assignee.id)

    # Parse tags
    tags = []
    if task.tags:
        try:
            tags = json.loads(task.tags)
        except json.JSONDecodeError:
            tags = []

    # Get scheduling info for this task
    task_schedule_result = None
    if task.start_date and task.end_date:
        task_issues = []
        if issues:
            # Filter issues for this task's assignee within task dates (simplified match by assignee)
            # A more precise match would check overload on specific dates,
            # here we just flag if assignee has overload issues generally during iteration
            # Ideally we'd map overload to specific task but that's complex
            pass

        task_schedule_result = {
            "scheduled_start": task.start_date.isoformat(),
            "scheduled_end": task.end_date.isoformat(),
            "issues": []  # Simplified for now
        }

    # Convert children recursively (excluding deferred)
    children = []
    for c in loaded_children:
        child_gantt = _task_to_gantt(c, iteration_end_date, issues, decisions, calendar_timezone=calendar_timezone)
        if child_gantt:  # Only add if not deferred
            children.append(child_gantt)

    # Dependencies
    dependencies = [
        dep.depends_on_id
        for dep in loaded_dependencies
    ]

    # Calculate progress (simple average for composite)
    progress = 0.0
    if is_composite and children:
        progress = sum(c.progress for c in children) / len(children)
    elif task.canceled_at is not None:
        # Withdrawn work shows no progress: its stored status is not how far along it is.
        progress = 0.0
    elif task.status == "closed":
        progress = 100.0
    elif task.status == "resolved":
        progress = 90.0
    elif task.status == "active":
        progress = 50.0
    # planned = 0.0 (default)

    is_delayed = signals["is_late_start"]

    return GanttTask(
        id=task.id,
        title=task.title,
        project_id=task.project_id,
        milestone_id=task.milestone_id,
        start_date=task.start_date,
        end_date=task.end_date,
        actual_start_date=task.actual_start_date,
        actual_end_date=task.actual_end_date,
        min_start_date=task.min_start_date,
        max_end_date=task.max_end_date,
        status=task.status,
        displayed_state=task.displayed_state,
        milestone=milestone,
        assignee=assignee,
        assignees=assignees,
        priority=task.priority,
        progress=progress,
        effort_days=task.effort_days,
        calculated_effort_days=_get_calculated_effort(task),
        effort_hours=task.effort_hours,
        version=task.version,
        is_overdue=is_overdue,
        **signals,
        is_delayed=is_delayed,
        tags=tags,
        is_composite=is_composite,
        is_optional=task.is_optional,
        is_outside_constraints=is_outside_constraints,
        children=children,
        dependencies=dependencies,
    )
