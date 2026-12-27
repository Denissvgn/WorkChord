"""Agent-authenticated PM setup and schedule-control commands."""

from typing import Annotated, NoReturn

from fastapi import APIRouter, Depends, File, Header, HTTPException, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import mcp_agent_tools
from app.database import get_db
from app.utils.agent_rationale import EncodedAgentRationale
from app.utils.not_found import is_plain_lookup_error
from app.models.agent import AgentActor
from app.routers.agent import get_agent_actor, require_agent_scopes
from app.schemas.agent import AgentTaskCreate, AgentTaskPatch
from app.schemas.agent_planning import (
    AgentPlanningCommandContext,
    AgentPlanningReceipt,
    AgentScheduleCommand,
)
from app.schemas.agent_routing import (
    TaskRoutingAssessmentCommand,
    TaskRoutingAssessmentListResponse,
    TaskRoutingAssessmentMutationReceipt,
    TaskRoutingAssessmentState,
)
from app.schemas.iteration import (
    IterationCreate,
    IterationPlanningReadinessSummary,
    IterationUpdate,
)
from app.schemas.project import (
    ProjectCreate,
    ProjectMilestoneCreateRequest,
    ProjectMilestoneUpdate,
    ProjectUpdate,
)
from app.schemas.team import (
    TeamMemberCreate,
    TeamMemberProfileCreate,
    TeamMemberProfileUpdate,
    TeamMemberUpdate,
    VacationCreate,
    VacationUpdate,
)
from app.schemas.triage import (
    TriageActionRequest,
    TriageClassificationSuggestionResponse,
    TriageConvertToTaskRequest,
    TriageConvertToTaskResponse,
    TriageDuplicateRequest,
    TriageItemCreate,
    TriageItemResponse,
    TriageItemUpdate,
    TriageSnoozeRequest,
)
from app.schemas.import_review import ImportDryRunResponse
from app.schemas.task_replacement import TaskReplacementCreate, TaskReplacementResponse
from app.schemas.manual_provenance import ManualProvenanceWrite
from app.services.agent_planning_service import AgentPlanningService
from app.services.agent_routing_policy import RoutingTermsRefusedError
from app.services.agent_routing_service import (
    AgentRoutingConflictError,
    AgentRoutingService,
)
from app.services.agent_service import (
    AgentConflictError,
    AgentPermissionError,
    require_scope,
)
from app.services.task_service import TaskVersionConflictError
from app.services.triage_service import TriageConflictError
from app.utils.source_link_policy import SourceLinkRefused


router = APIRouter()


async def get_agent_planning_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentPlanningService:
    """Return the request-scoped PM setup command adapter."""
    return AgentPlanningService(db)


async def get_agent_routing_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentRoutingService:
    """Return the request-scoped model-aware routing service."""
    return AgentRoutingService(db)


async def get_agent_planning_command_context(
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
) -> AgentPlanningCommandContext:
    """Validate required durable-audit headers for one PM command."""
    try:
        return AgentPlanningCommandContext(
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


def _handle_agent_error(exc: Exception) -> NoReturn:
    """Map safe command-domain errors to stable HTTP status codes."""
    if isinstance(exc, AgentPermissionError):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    if isinstance(exc, AgentRoutingConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail())
    if isinstance(exc, TaskVersionConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail())
    if isinstance(exc, AgentConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if isinstance(exc, TriageConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
    if is_plain_lookup_error(exc):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))
    if isinstance(exc, SourceLinkRefused):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail())
    if isinstance(exc, RoutingTermsRefusedError):
        # The same refusal request validation gives, e.g. for a key outside the vocabulary.
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(exc))
    if isinstance(exc, ValueError):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    raise exc


@router.get(
    "/agent/planning/iterations/{iteration_id}/readiness",
    response_model=IterationPlanningReadinessSummary,
)
async def get_iteration_plan_readiness(
    iteration_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Read the six plan checkpoints people see, with one state each."""
    try:
        require_scope(actor, "planning:read")
        summary = await mcp_agent_tools.get_iteration_plan_readiness(db, iteration_id)
    except Exception as exc:
        _handle_agent_error(exc)
    if summary is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Iteration not found")
    return summary


@router.post(
    "/agent/planning/iterations/import/dry-run",
    response_model=ImportDryRunResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
@router.post(
    "/agent/planning/iterations/{iteration_id}/import/dry-run",
    response_model=ImportDryRunResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def dry_run_iteration_import(
    file: Annotated[UploadFile, File(...)],
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    iteration_id: int | None = None,
):
    """Return the exact changes a JSON plan import would make; nothing is written."""
    from app.routers.export import _read_json_upload, _validate_import_data
    try:
        require_scope(actor, "planning:write")
    except Exception as exc:
        _handle_agent_error(exc)
    data = await _read_json_upload(file)
    _validate_import_data(data)
    from app.services.import_review_service import ImportFileInvalid
    try:
        return await mcp_agent_tools.preview_iteration_import(db, actor, iteration_id, data)
    except ImportFileInvalid as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail()) from exc
    except Exception as exc:
        _handle_agent_error(exc)


@router.get(
    "/agent/planning/tasks/{task_id}/routing-assessment",
    response_model=TaskRoutingAssessmentState,
)
async def get_task_routing_assessment(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)],
):
    """Read the current task-version-bound routing assessment state."""
    try:
        return await service.get_assessment_state(task_id, actor)
    except Exception as exc:
        _handle_agent_error(exc)


@router.get(
    "/agent/planning/tasks/{task_id}/routing-assessments",
    response_model=TaskRoutingAssessmentListResponse,
)
async def list_task_routing_assessments(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)],
    limit: int = Query(default=100, ge=1, le=100),
):
    """List bounded append-only routing-assessment history newest first."""
    try:
        return await service.list_assessments(
            task_id,
            actor,
            limit=limit,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/tasks/{task_id}/routing-assessment",
    response_model=TaskRoutingAssessmentMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_task_routing_assessment(
    task_id: int,
    data: TaskRoutingAssessmentCommand,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Append one audited routing assessment for the expected task version."""
    try:
        return await service.create_assessment(
            task_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/projects",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_project(
    data: ProjectCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create a project through the planning domain service."""
    try:
        return await service.create_project(
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/projects/{project_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Partially update a project through the planning domain service."""
    try:
        return await service.update_project(
            project_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/projects/{project_id}/milestones",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_project_milestone(
    project_id: int,
    data: ProjectMilestoneCreateRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create one project-scoped milestone through the planning service."""
    try:
        return await service.create_milestone(
            project_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/projects/{project_id}/milestones/{milestone_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def update_project_milestone(
    project_id: int,
    milestone_id: int,
    data: ProjectMilestoneUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Update one milestone inside its project scope."""
    try:
        return await service.update_milestone(
            project_id,
            milestone_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.delete(
    "/agent/planning/projects/{project_id}/milestones/{milestone_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def delete_project_milestone(
    project_id: int,
    milestone_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Delete one milestone while retaining an exact detachment receipt."""
    try:
        return await service.delete_milestone(
            project_id,
            milestone_id,
            actor,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/iterations/{iteration_id}/tasks",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_planning_task(
    iteration_id: int,
    data: AgentTaskCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create one decomposed task with complete PM command metadata."""
    try:
        return await service.create_task(
            iteration_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/tasks/{task_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def patch_planning_task(
    task_id: int,
    data: AgentTaskPatch,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Patch decomposition fields with optimistic version and exact replay."""
    try:
        return await service.patch_task(
            task_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.get(
    "/agent/planning/tasks/{task_id}/replacement",
    response_model=TaskReplacementResponse,
)
async def get_task_replacement(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Read the replacement or supersession disposition this task takes part in."""
    try:
        return await mcp_agent_tools.get_task_replacement(db, actor, task_id)
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/tasks/{task_id}/replacement",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def record_task_replacement(
    task_id: int,
    data: TaskReplacementCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Replace an unaccepted task with a fresh one under a recorded owner decision."""
    try:
        return await service.record_task_replacement(task_id, actor, data, command=command)
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/tasks/{task_id}/manual-provenance",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def record_manual_provenance(
    task_id: int,
    data: ManualProvenanceWrite,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Record who executed resolved work delivered outside recorded runs, and its exact candidate."""
    try:
        return await service.record_manual_provenance(task_id, actor, data, command=command)
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/iterations",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_iteration(
    data: IterationCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create an iteration through the iteration domain service."""
    try:
        return await service.create_iteration(
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/iterations/{iteration_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def update_iteration(
    iteration_id: int,
    data: IterationUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Partially update an iteration through the iteration domain service."""
    try:
        return await service.update_iteration(
            iteration_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/team-member-profiles",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def create_profile(
    data: TeamMemberProfileCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create a reusable team profile through the team domain service."""
    try:
        return await service.create_profile(
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/team-member-profiles/{profile_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def update_profile(
    profile_id: int,
    data: TeamMemberProfileUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Partially update a reusable team profile."""
    try:
        return await service.update_profile(
            profile_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/iterations/{iteration_id}/team-members",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def create_team_member(
    iteration_id: int,
    data: TeamMemberCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Add one capacity owner to an iteration."""
    try:
        return await service.create_team_member(
            iteration_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/team-members/{member_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def update_team_member(
    member_id: int,
    data: TeamMemberUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Partially update one iteration capacity owner."""
    try:
        return await service.update_team_member(
            member_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/team-members/{member_id}/vacations",
    response_model=AgentPlanningReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def create_vacation(
    member_id: int,
    data: VacationCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create one validated vacation period."""
    try:
        return await service.create_vacation(
            member_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/vacations/{vacation_id}",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def update_vacation(
    vacation_id: int,
    data: VacationUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Partially update one validated vacation period."""
    try:
        return await service.update_vacation(
            vacation_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/iterations/{iteration_id}/schedule/preview",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def preview_schedule(
    iteration_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Preview scheduling in a rolled-back savepoint and persist only its receipt."""
    try:
        return await service.preview_schedule(
            iteration_id,
            actor,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/iterations/{iteration_id}/schedule/apply",
    response_model=AgentPlanningReceipt,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def apply_schedule(
    iteration_id: int,
    data: AgentScheduleCommand,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentPlanningService, Depends(get_agent_planning_service)],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Apply a preview token set with task-level optimistic concurrency."""
    try:
        return await service.apply_schedule(
            iteration_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


def _require_triage_result(result, triage_item_id: int):
    """Map a shared triage adapter's missing result into the REST domain contract."""
    if result is None:
        raise LookupError(f"Triage item with id {triage_item_id} not found")
    return result


@router.post(
    "/agent/planning/triage",
    response_model=TriageItemResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def create_planning_triage_item(
    data: TriageItemCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Create one actor-attributed triage item through the shared command adapter."""
    try:
        require_scope(actor, "planning:write")
        return await mcp_agent_tools.create_triage_item(
            db,
            actor,
            data.model_dump(mode="json"),
            idempotency_key=command.idempotency_key,
            rationale=command.rationale,
            correlation_id=command.correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/triage/{triage_item_id}/classify",
    response_model=TriageClassificationSuggestionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def classify_planning_triage_item(
    triage_item_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Persist one exact advisory classification through the shared adapter."""
    try:
        require_scope(actor, "planning:write")
        result = await mcp_agent_tools.classify_triage_item(
            db,
            actor,
            triage_item_id,
            idempotency_key=command.idempotency_key,
            rationale=command.rationale,
            correlation_id=command.correlation_id,
        )
        return _require_triage_result(result, triage_item_id)
    except Exception as exc:
        _handle_agent_error(exc)


@router.patch(
    "/agent/planning/triage/{triage_item_id}",
    response_model=TriageItemResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def update_planning_triage_item(
    triage_item_id: int,
    data: TriageItemUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Update editable triage metadata through the shared durable adapter."""
    try:
        require_scope(actor, "planning:write")
        result = await mcp_agent_tools.update_triage_item(
            db,
            actor,
            triage_item_id,
            data.model_dump(mode="json", exclude_unset=True),
            idempotency_key=command.idempotency_key,
            rationale=command.rationale,
            correlation_id=command.correlation_id,
        )
        return _require_triage_result(result, triage_item_id)
    except Exception as exc:
        _handle_agent_error(exc)


async def _run_triage_action(
    adapter,
    *,
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    data,
    command: AgentPlanningCommandContext,
):
    """Invoke one shared durable triage action with the REST command context."""
    require_scope(actor, "planning:write")
    result = await adapter(
        db,
        actor,
        triage_item_id,
        data.model_dump(mode="json", exclude_unset=True),
        idempotency_key=command.idempotency_key,
        rationale=command.rationale,
        correlation_id=command.correlation_id,
    )
    return _require_triage_result(result, triage_item_id)


@router.post(
    "/agent/planning/triage/{triage_item_id}/accept",
    response_model=TriageItemResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def accept_planning_triage_item(
    triage_item_id: int,
    data: TriageActionRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Accept one triage item with an exact actor-attributed receipt."""
    try:
        return await _run_triage_action(
            mcp_agent_tools.accept_triage_item,
            db=db,
            actor=actor,
            triage_item_id=triage_item_id,
            data=data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/triage/{triage_item_id}/decline",
    response_model=TriageItemResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def decline_planning_triage_item(
    triage_item_id: int,
    data: TriageActionRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Decline one triage item with an exact actor-attributed receipt."""
    try:
        return await _run_triage_action(
            mcp_agent_tools.decline_triage_item,
            db=db,
            actor=actor,
            triage_item_id=triage_item_id,
            data=data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/triage/{triage_item_id}/snooze",
    response_model=TriageItemResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def snooze_planning_triage_item(
    triage_item_id: int,
    data: TriageSnoozeRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Snooze one triage item with an exact actor-attributed receipt."""
    try:
        return await _run_triage_action(
            mcp_agent_tools.snooze_triage_item,
            db=db,
            actor=actor,
            triage_item_id=triage_item_id,
            data=data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/triage/{triage_item_id}/mark-duplicate",
    response_model=TriageItemResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def mark_planning_triage_item_duplicate(
    triage_item_id: int,
    data: TriageDuplicateRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Record one duplicate disposition through the shared durable adapter."""
    try:
        return await _run_triage_action(
            mcp_agent_tools.mark_triage_item_duplicate,
            db=db,
            actor=actor,
            triage_item_id=triage_item_id,
            data=data,
            command=command,
        )
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/planning/triage/{triage_item_id}/convert-to-task",
    response_model=TriageConvertToTaskResponse,
    dependencies=[Depends(require_agent_scopes("planning:write"))],
)
async def convert_planning_triage_item_to_task(
    triage_item_id: int,
    data: TriageConvertToTaskRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Convert one triage item through the same locked exact-replay adapter as MCP."""
    try:
        require_scope(actor, "planning:write")
        result = await mcp_agent_tools.convert_triage_to_task(
            db,
            actor,
            triage_item_id,
            data.model_dump(mode="json"),
            idempotency_key=command.idempotency_key,
            rationale=command.rationale,
            correlation_id=command.correlation_id,
        )
        return _require_triage_result(result, triage_item_id)
    except Exception as exc:
        _handle_agent_error(exc)
