"""LLM API router."""
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.authority import AuthorityError, internal_authority, require_project
from app.database import get_db
from app.models import Iteration, Project, ProjectMilestone, Task, WorkTemplate
from app.models.identity import CommandAudit
from app.schemas.llm import (
    FormalizeDraftRequest, FormalizeRequest, FormalizeResponse,
    ImproveDescriptionRequest, ImproveDescriptionResponse,
    ExplainScheduleRequest, ExplainScheduleResponse,
    GroundedAISuggestionResponse, TaskAISuggestRequest,
)
from app.services.llm_service import LLMService
from app.services.task_service import TaskService
from app.services.scheduler_service import SchedulerService


def _writes_some_project(authority) -> bool:
    """Whether the caller may edit work in at least one project: the floor for the authoring helpers.

    A workspace member without a project role edits only unscoped work, so it
    does not qualify; a workspace admin and a trusted-local session edit every
    project.
    """
    if authority is None or authority.read_only:
        return False
    if authority.operator or authority.local:
        return authority.allows(None, "edit")
    return any(authority.allows(project_id, "edit") for project_id in authority.projects)


async def require_authoring_access(request: Request) -> None:
    """The AI authoring helpers are open to people who can edit project work.

    Each route then checks edit on the project it reads: an existing task's project
    is checked before the route runs; a draft or an iteration names its own.
    """
    if not _writes_some_project(getattr(request.state, "authority", None)):
        raise AuthorityError("project_write_required", "Editing work in a project is required to use the authoring helpers.")


async def _record_authoring_call(db: AsyncSession, operation: str, *, project_id=None, task_id=None, iteration_id=None) -> None:
    """Audit one authoring call under the caller, then end the transaction before the slow provider call.

    Whatever the route computed in its transaction is rolled back first; only
    the audit row is kept. Explain-schedule runs the scheduler in a preview
    transaction, so it leaves nothing for this rollback to undo beyond its locks.
    """
    from app.services.identity_service import acting_principal_id
    await db.rollback()
    authority = db.info.get("authority")
    principal_id = await acting_principal_id(db)
    with internal_authority(db):
        db.add(CommandAudit(principal_id=principal_id, project_id=project_id, action="ai_authoring_requested",
            source=authority.source if authority else "rest",
            correlation_id=authority.correlation_id if authority else "ai-authoring",
            details={"operation": operation, "task_id": task_id, "iteration_id": iteration_id}))
        await db.commit()


router = APIRouter(dependencies=[Depends(require_authoring_access)])


async def get_llm_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
) -> LLMService:
    """Dependency for LLM service."""
    service = await LLMService.from_runtime(db)
    # Runtime settings are now materialized into the provider client. Release
    # the read transaction before a slow external call can begin.
    await db.rollback()
    return service


async def _task_ai_context_pack(
    db: AsyncSession,
    data: TaskAISuggestRequest,
    task: Task | None = None,
) -> dict:
    """Build a compact source-labelled context pack for grounded task AI."""
    form = data.model_dump()
    context: dict = {
        "form": form,
        "user_context": data.user_context,
        "persisted_task_id": task.id if task else None,
    }

    if task:
        context.update(
            {
                "task_title": task.title,
                "task_description": task.description,
                "task_status": task.status,
                "task_priority": task.priority,
                "task_tags": task.tags or [],
                "task_source": task.source,
                "task_source_url": task.source_url,
                "task_external_key": task.external_key,
            }
        )

    project_id = data.project_id or (task.project_id if task else None)
    if project_id:
        project = await db.get(Project, project_id)
        if project:
            context["project"] = {
                "id": project.id,
                "name": project.name,
                "description": project.description,
                "status": project.status,
                "health": project.health,
                "target_date": project.target_date,
            }

    milestone_id = data.milestone_id or (task.milestone_id if task else None)
    if milestone_id:
        milestone = await db.get(ProjectMilestone, milestone_id)
        if milestone:
            context["milestone"] = {
                "id": milestone.id,
                "project_id": milestone.project_id,
                "name": milestone.name,
                "description": milestone.description,
                "status": milestone.status,
                "target_date": milestone.target_date,
            }

    if data.template_id:
        template = await db.get(WorkTemplate, data.template_id)
        if template:
            context["template"] = {
                "id": template.id,
                "name": template.name,
                "description": template.description,
                "default_title": template.default_title,
                "default_description": template.default_description,
                "default_priority": template.default_priority,
                "default_effort_days": template.default_effort_days,
                "default_labels": template.default_labels or [],
                "default_checklist": template.default_checklist or [],
            }

    dependency_ids = data.depends_on
    if dependency_ids:
        result = await db.execute(select(Task).where(Task.id.in_(dependency_ids)))
        dependencies = result.scalars().all()
        context["dependencies"] = [
            {
                "id": dependency.id,
                "title": dependency.title,
                "status": dependency.status,
                "start_date": dependency.start_date,
                "end_date": dependency.end_date,
            }
            for dependency in dependencies
        ]

    return context


@router.post("/tasks/draft/formalize", response_model=FormalizeResponse)
async def formalize_task_draft(
    data: FormalizeDraftRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)]
):
    """Formalize unsaved task form data using LLM/fallback behavior."""
    title = data.title.strip()
    if not title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task title is required",
        )

    await _record_authoring_call(db, "formalize_draft")
    return await llm_service.formalize_task(
        title=title,
        description=data.description,
        context=data.context,
    )


@router.post("/tasks/draft/improve-description", response_model=ImproveDescriptionResponse)
async def improve_task_description_draft(
    data: ImproveDescriptionRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)]
):
    """Improve an unsaved task description using LLM/fallback behavior."""
    await _record_authoring_call(db, "improve_description_draft")
    return await llm_service.improve_description(
        current_description=data.current_description,
        context=data.context,
    )


@router.post("/tasks/ai/suggest", response_model=GroundedAISuggestionResponse)
async def suggest_task_draft(
    data: TaskAISuggestRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
):
    """Generate grounded advisory suggestions for unsaved task form data."""
    if not data.title.strip() and not (data.description or "").strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Task title or description is required",
        )
    if data.project_id is not None:
        require_project(db, data.project_id, "edit")
    context_pack = await _task_ai_context_pack(db, data)
    await _record_authoring_call(db, "suggest_draft", project_id=data.project_id)
    return await llm_service.suggest_task(context_pack)


@router.post("/tasks/{task_id}/formalize", response_model=FormalizeResponse)
async def formalize_task(
    task_id: int,
    data: FormalizeRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)]
):
    """Formalize a task using LLM."""
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    title = task.title
    description = task.description
    await _record_authoring_call(db, "formalize_task", project_id=task.project_id, task_id=task.id)
    return await llm_service.formalize_task(
        title=title,
        description=description,
        context=data.context
    )


@router.post("/tasks/{task_id}/improve-description", response_model=ImproveDescriptionResponse)
async def improve_task_description(
    task_id: int,
    data: ImproveDescriptionRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)]
):
    """Improve task description using LLM."""
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id)

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found"
        )

    current_description = data.current_description or task.description or ""
    await _record_authoring_call(db, "improve_description", project_id=task.project_id, task_id=task.id)
    return await llm_service.improve_description(
        current_description=current_description,
        context=data.context
    )


@router.post("/tasks/{task_id}/ai/suggest", response_model=GroundedAISuggestionResponse)
async def suggest_existing_task(
    task_id: int,
    data: TaskAISuggestRequest,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
):
    """Generate grounded advisory suggestions for an existing task."""
    task_service = TaskService(db)
    task = await task_service.get_by_id(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task with id {task_id} not found",
        )
    context_pack = await _task_ai_context_pack(db, data, task=task)
    await _record_authoring_call(db, "suggest_task", project_id=task.project_id, task_id=task.id)
    return await llm_service.suggest_task(context_pack)


@router.post("/iterations/{iteration_id}/explain-schedule", response_model=ExplainScheduleResponse)
async def explain_schedule(
    iteration_id: int,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    llm_service: Annotated[LLMService, Depends(get_llm_service)],
    data: Annotated[ExplainScheduleRequest | None, Body()] = None,
):
    """Generate human-readable explanation for iteration schedule."""
    iteration = await db.get(Iteration, iteration_id)
    if iteration is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not schedule iteration {iteration_id}"
        )
    project_id = iteration.project_id
    require_project(db, project_id, "edit")
    # The request owns a preview transaction (see request_command_mode): the
    # decisions are computed without committing, and what the scheduler wrote or
    # reserved is rolled back before the audit row is recorded.
    scheduler_service = SchedulerService(db)
    schedule_result = await scheduler_service.schedule_iteration(iteration_id, commit=False)

    if not schedule_result.success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Could not schedule iteration {iteration_id}"
        )

    request = data or ExplainScheduleRequest()
    await _record_authoring_call(db, "explain_schedule", project_id=project_id, iteration_id=iteration_id)
    return await llm_service.explain_schedule(
        decisions=schedule_result.decisions,
        workload_issues=schedule_result.workload_issues,
        detail_level=request.detail_level
    )
