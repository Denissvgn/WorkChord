"""Project API router."""
from typing import Annotated, Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user_session import UserSession
from app.schemas.common import MessageResponse
from app.schemas.iteration import IterationResponse
from app.schemas.project import (
    InitiativeCreate,
    InitiativeResponse,
    InitiativeUpdate,
    ProjectCreate,
    ProjectMilestoneCreateRequest,
    ProjectMilestoneDeleteResponse,
    ProjectMilestoneResponse,
    ProjectMilestoneUpdate,
    ProjectPortfolioSummary,
    ProjectPortfolioPage,
    ProjectResponse,
    ProjectPage,
    ProjectSummary,
    ProjectUpdate,
    ProjectUpdateEntryCreate,
    ProjectUpdateEntryResponse,
    RoadmapMilestonePage,
)
from app.query_limits import MAX_BOUNDED_LIST_ITEMS
from app.schemas.release import (
    ReleaseArchiveRequest,
    ReleaseCreateRequest,
    ReleaseDeploymentCreate,
    ReleaseDeploymentResponse,
    ReleaseMoveCheckResponse,
    ReleaseMoveRequest,
    ReleaseResponse,
    ReleaseUpdateRequest,
)
from app.schemas.task import TaskResponse
from app.services import session_service
from app.services.iteration_service import IterationService
from app.services.language_service import (
    backend_error_message,
    entity_deleted_message,
    entity_not_found_message,
    resolve_runtime_ui_language,
    scoped_entity_not_found_message,
)
from app.services.project_service import ProjectService
from app.services.release_deployment_service import (
    ReleaseDeploymentConflictError,
    ReleaseDeploymentService,
)
from app.services.release_service import ReleaseRefusal, ReleaseService
from app.services.task_service import TaskService

from app.services.accepted_prerequisites import with_acceptance_state

router = APIRouter()


async def get_project_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
) -> ProjectService:
    """Dependency for project service."""
    return ProjectService(db)


async def get_release_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
) -> ReleaseService:
    """Dependency for release service."""
    return ReleaseService(db)


async def _localized_detail(service: Any, message: str) -> str:
    ui_language = await resolve_runtime_ui_language(service.db)
    return backend_error_message(message, ui_language)


async def _not_found_detail(service: Any, entity: str, entity_id: int) -> str:
    ui_language = await resolve_runtime_ui_language(service.db)
    return entity_not_found_message(entity, entity_id, ui_language)


async def _scoped_not_found_detail(
    service: Any,
    entity: str,
    entity_id: int,
    scope: str,
    scope_id: int,
) -> str:
    ui_language = await resolve_runtime_ui_language(service.db)
    return scoped_entity_not_found_message(entity, entity_id, scope, scope_id, ui_language)


@router.get("/projects/portfolio-summaries/page", response_model=ProjectPortfolioPage)
async def get_portfolio_summary_page(service: Annotated[ProjectService, Depends(get_project_service)],
    limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0), upper_id: int | None = Query(default=None, ge=0)):
    return await service.portfolio_page(limit=limit, after_id=after_id, upper_id=upper_id)


@router.get("/projects/page", response_model=ProjectPage)
async def get_project_page(service: Annotated[ProjectService, Depends(get_project_service)],
    limit: int = Query(default=100, ge=1, le=100), after_id: int = Query(default=0, ge=0),
    upper_id: int | None = Query(default=None, ge=0)):
    return await service.project_page(limit=limit, after_id=after_id, upper_id=upper_id)


@router.get("/projects", response_model=list[ProjectResponse])
async def list_projects(
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """List all projects."""
    return await service.list_projects()


@router.get(
    "/projects/portfolio-summaries",
    response_model=list[ProjectPortfolioSummary],
)
async def list_project_portfolio_summaries(
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """List compact project signals without one request per portfolio row."""
    return await service.list_portfolio_summaries()


@router.get("/roadmap/milestones", response_model=RoadmapMilestonePage)
async def list_roadmap_milestones(
    service: Annotated[ProjectService, Depends(get_project_service)],
    after_id: Annotated[int | None, Query(ge=0)] = None,
    limit: Annotated[int, Query(ge=1, le=MAX_BOUNDED_LIST_ITEMS)] = MAX_BOUNDED_LIST_ITEMS,
):
    """List a bounded cursor page of portfolio milestone markers."""
    milestones, next_cursor = await service.list_portfolio_milestones(
        after_id=after_id,
        limit=limit,
    )
    return RoadmapMilestonePage(items=milestones, next_cursor=next_cursor)


@router.get("/initiatives", response_model=list[InitiativeResponse])
async def list_initiatives(
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """List all initiatives."""
    return await service.list_initiatives()


@router.post("/initiatives", response_model=InitiativeResponse, status_code=status.HTTP_201_CREATED)
async def create_initiative(
    data: InitiativeCreate,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Create an initiative."""
    try:
        return await service.create_initiative(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )


@router.get("/initiatives/{initiative_id}", response_model=InitiativeResponse)
async def get_initiative(
    initiative_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Get an initiative by ID."""
    initiative = await service.get_initiative_by_id(initiative_id)
    if not initiative:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "initiative", initiative_id),
        )
    return initiative


@router.put("/initiatives/{initiative_id}", response_model=InitiativeResponse)
async def update_initiative(
    initiative_id: int,
    data: InitiativeUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Update an initiative."""
    try:
        initiative = await service.update_initiative(initiative_id, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )

    if not initiative:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "initiative", initiative_id),
        )
    return initiative


@router.delete("/initiatives/{initiative_id}", response_model=MessageResponse)
async def delete_initiative(
    initiative_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Delete an initiative and leave assigned projects intact."""
    deleted = await service.delete_initiative(initiative_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "initiative", initiative_id),
        )
    ui_language = await resolve_runtime_ui_language(service.db)
    return MessageResponse(message=entity_deleted_message("initiative", initiative_id, ui_language), success=True)


@router.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    data: ProjectCreate,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Create a project."""
    try:
        return await service.create(data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )


@router.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Get a project by ID."""
    project = await service.get_by_id(project_id)
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return project


@router.put("/projects/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Update a project."""
    try:
        project = await service.update(project_id, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )

    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return project


@router.post(
    "/projects/{project_id}/updates",
    response_model=ProjectUpdateEntryResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_update(
    project_id: int,
    data: ProjectUpdateEntryCreate,
    service: Annotated[ProjectService, Depends(get_project_service)],
    current_session: Annotated[UserSession, Depends(session_service.get_current_session)],
):
    """Create an append-only structured update for a project."""
    update_entry = await service.create_project_update(
        project_id=project_id,
        data=data,
        created_by_session_id=current_session.id,
    )
    if update_entry is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return update_entry


@router.get(
    "/projects/{project_id}/updates",
    response_model=list[ProjectUpdateEntryResponse],
)
async def list_project_updates(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """List append-only structured updates for a project."""
    updates = await service.list_project_updates(project_id)
    if updates is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return updates


@router.get(
    "/projects/{project_id}/milestones",
    response_model=list[ProjectMilestoneResponse],
)
async def list_project_milestones(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """List milestones for a project in roadmap order."""
    milestones = await service.list_milestones(project_id)
    if milestones is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return milestones


@router.post(
    "/projects/{project_id}/milestones",
    response_model=ProjectMilestoneResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_milestone(
    project_id: int,
    data: ProjectMilestoneCreateRequest,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """Create a project-scoped milestone."""
    milestone = await service.create_milestone(project_id, data)
    if milestone is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return milestone


@router.patch(
    "/projects/{project_id}/milestones/{milestone_id}",
    response_model=ProjectMilestoneResponse,
)
async def update_project_milestone(
    project_id: int,
    milestone_id: int,
    data: ProjectMilestoneUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """Update a milestone that belongs to the project path."""
    milestone = await service.update_milestone(project_id, milestone_id, data)
    if milestone is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _scoped_not_found_detail(service, "milestone", milestone_id, "project", project_id),
        )
    return milestone


@router.delete(
    "/projects/{project_id}/milestones/{milestone_id}",
    response_model=ProjectMilestoneDeleteResponse,
)
async def delete_project_milestone(
    project_id: int,
    milestone_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """Delete a project milestone while keeping linked tasks."""
    detached_task_count = await service.delete_milestone(project_id, milestone_id)
    if detached_task_count is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _scoped_not_found_detail(service, "milestone", milestone_id, "project", project_id),
        )
    ui_language = await resolve_runtime_ui_language(service.db)
    return ProjectMilestoneDeleteResponse(
        success=True,
        message=entity_deleted_message("project_milestone", milestone_id, ui_language),
        detached_task_count=detached_task_count,
    )


@router.get(
    "/projects/{project_id}/iterations",
    response_model=list[IterationResponse],
)
async def list_project_iterations(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
):
    """List iterations explicitly scoped to a project."""
    iterations = await service.list_iterations(project_id)
    if iterations is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )

    iteration_service = IterationService(service.db)
    return [iteration_service.to_response(iteration) for iteration in iterations]


@router.get(
    "/projects/{project_id}/releases",
    response_model=list[ReleaseResponse],
)
async def list_project_releases(
    project_id: int,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """List releases for a project."""
    releases = await service.list_for_project(project_id)
    if releases is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return releases


@router.post(
    "/projects/{project_id}/releases",
    response_model=ReleaseResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_project_release(
    project_id: int,
    data: ReleaseCreateRequest,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """Create a release for a project."""
    try:
        release = await service.create_for_project(project_id, data)
    except ReleaseRefusal as exc:
        raise _release_refusal(exc) from exc
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )

    if release is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return release


@router.get("/releases/{release_id}", response_model=ReleaseResponse)
async def get_release(
    release_id: int,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """Get a release by ID."""
    release = await service.get_by_id(release_id)
    if not release:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "release", release_id),
        )
    return release


@router.put("/releases/{release_id}", response_model=ReleaseResponse)
async def update_release(
    release_id: int,
    data: ReleaseUpdateRequest,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """Update release metadata and task links."""
    try:
        release = await service.update(release_id, data)
    except ReleaseRefusal as exc:
        raise _release_refusal(exc) from exc
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=await _localized_detail(service, str(e)),
        )

    if not release:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "release", release_id),
        )
    return release


async def get_release_deployment_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]
) -> ReleaseDeploymentService:
    """Dependency for release deployment records."""
    return ReleaseDeploymentService(db)


@router.get(
    "/projects/{project_id}/releases/{release_id}/deployments",
    response_model=list[ReleaseDeploymentResponse],
)
async def list_release_deployments(
    project_id: int,
    release_id: int,
    service: Annotated[ReleaseDeploymentService, Depends(get_release_deployment_service)],
):
    """List a release's recorded deployments, newest first."""
    deployments = await service.list_for_release(project_id, release_id)
    if deployments is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _scoped_not_found_detail(service, "release", release_id, "project", project_id),
        )
    return deployments


@router.post(
    "/projects/{project_id}/releases/{release_id}/deployments",
    response_model=ReleaseDeploymentResponse,
    status_code=status.HTTP_201_CREATED,
    responses={200: {"description": "The deployment was already recorded with the same facts."}},
)
async def record_release_deployment(
    project_id: int,
    release_id: int,
    data: ReleaseDeploymentCreate,
    request: Request,
    response: Response,
    service: Annotated[ReleaseDeploymentService, Depends(get_release_deployment_service)],
):
    """Record one deployment of a release; a repeated submission returns the recorded one."""
    authority = getattr(request.state, "authority", None)
    recorded_via = "mcp" if authority is not None and authority.source == "mcp" else "rest"
    try:
        result = await service.record(project_id, release_id, data, recorded_via=recorded_via)
    except ReleaseDeploymentConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=await _localized_detail(service, str(e)),
        )
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _scoped_not_found_detail(service, "release", release_id, "project", project_id),
        )
    deployment, created = result
    if not created:
        response.status_code = status.HTTP_200_OK
    return deployment


def _release_refusal(exc: ReleaseRefusal) -> HTTPException:
    return HTTPException(status_code=exc.status, detail=exc.detail())


@router.get(
    "/projects/{project_id}/releases/by-version",
    response_model=ReleaseResponse,
)
async def get_project_release_by_version(
    project_id: int,
    service: Annotated[ReleaseService, Depends(get_release_service)],
    version: Annotated[str, Query(min_length=1, max_length=100)],
):
    """Return the one eligible release with this version; archived and canceled releases never match."""
    try:
        return await service.find_eligible_by_version(project_id, version)
    except ReleaseRefusal as exc:
        raise _release_refusal(exc) from exc


@router.get("/releases/{release_id}/move-check", response_model=ReleaseMoveCheckResponse)
async def check_release_move(
    release_id: int,
    service: Annotated[ReleaseService, Depends(get_release_service)],
    target_project_id: Annotated[int, Query(ge=1)],
    expected_project_id: Annotated[Optional[int], Query(ge=1)] = None,
    unlink_task_ids: Annotated[list[int], Query(max_length=500)] = [],
):
    """Report every reason a move would be refused, and the links it would need resolved, without changing anything."""
    check = await service.check_move(release_id, ReleaseMoveRequest(
        target_project_id=target_project_id,
        expected_project_id=expected_project_id,
        unlink_task_ids=unlink_task_ids,
    ))
    if check is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "release", release_id),
        )
    return check


@router.post("/releases/{release_id}/move", response_model=ReleaseResponse)
async def move_release(
    release_id: int,
    data: ReleaseMoveRequest,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """Move a release to another project, keeping its ID, dates, notes, links and history."""
    try:
        release = await service.move(release_id, data)
    except ReleaseRefusal as exc:
        raise _release_refusal(exc) from exc
    if release is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "release", release_id),
        )
    return release


@router.post("/releases/{release_id}/archive", response_model=ReleaseResponse)
async def archive_release(
    release_id: int,
    data: ReleaseArchiveRequest,
    service: Annotated[ReleaseService, Depends(get_release_service)],
):
    """Archive a historical release with a reason, keeping its links and history."""
    try:
        release = await service.archive(release_id, data)
    except ReleaseRefusal as exc:
        raise _release_refusal(exc) from exc
    if release is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "release", release_id),
        )
    return release


@router.delete("/projects/{project_id}", response_model=MessageResponse)
async def delete_project(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
    detach_tasks: bool = Query(False),
):
    """Delete a project, optionally detaching linked tasks first."""
    result = await service.delete(project_id, detach_tasks=detach_tasks)
    if result == "not_found":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    if result == "has_tasks":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "project_has_tasks", "message": await _localized_detail(service, "Project has linked tasks. Use detach_tasks=true to delete and detach tasks.")},
        )

    ui_language = await resolve_runtime_ui_language(service.db)
    return MessageResponse(message=entity_deleted_message("project", project_id, ui_language), success=True)


@router.get("/projects/{project_id}/tasks", response_model=list[TaskResponse])
@with_acceptance_state
async def get_project_tasks(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)],
    status_filter: Annotated[Optional[str], Query(
        alias="status", description="A displayed state: planned, active, resolved, closed, postponed, canceled or superseded. "
        "With it the response is a flat list of the tasks at any depth shown in that state, not the tree roots.")] = None,
):
    """Get linked project task tree roots, or the tasks shown in one state."""
    if status_filter is not None:
        from app.services.task_display_state import validate_state_filter
        try:
            validate_state_filter(status_filter)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=[{"type": "value_error", "loc": ["query", "status"], "msg": str(exc)}]) from exc
    tasks = await service.get_tasks(project_id, status_filter)
    if tasks is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )

    task_service = TaskService(service.db)
    return [task_service.task_to_response(task) for task in tasks]


@router.get("/projects/{project_id}/summary", response_model=ProjectSummary)
async def get_project_summary(
    project_id: int,
    service: Annotated[ProjectService, Depends(get_project_service)]
):
    """Get project summary metrics."""
    summary = await service.get_summary(project_id)
    if summary is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=await _not_found_detail(service, "project", project_id),
        )
    return summary
