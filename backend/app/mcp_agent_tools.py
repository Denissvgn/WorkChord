"""Framework-neutral MCP tool handlers for agent task access.

These functions intentionally delegate to domain services so REST and MCP use
the same audited command and read-model paths.
"""

from app.commands import commit_or_flush
from app.schemas.execution_usage import ExecutionUsageWrite
from app.services.execution_usage_service import ExecutionUsageService
import asyncio
import hashlib
import json
import os
import secrets
import tomllib
from decimal import Decimal
from importlib.metadata import PackageNotFoundError, version as package_version
from pathlib import Path
from typing import Any, Callable, Optional, Sequence

from pydantic import BaseModel, TypeAdapter
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent_contract import agent_contract_features
from app.config import get_settings
from app.models.agent import AgentActor, AgentIdempotencyRecord
from app.project_access import db_project_access_notice, with_access_notice
from app.schemas.agent import (
    AgentCapabilitiesResponse,
    AgentDiscoveryTriageCreate,
    AgentPipelinePage,
    AgentPipelinePageQuery,
    AgentProjectUpdateCreate,
    AgentActorDrain,
    AgentRetainedEstimate,
    AgentRecoveryRelease,
    AgentRecoveryRequeue,
    AgentReviewVerdict,
    AgentRunDetailResponse,
    AgentRunCreate,
    AgentRunEventResponse,
    AgentRunEventCreate,
    AgentRunFinish,
    AgentTaskAssignmentCreate,
    AgentTaskAssignmentUpdate,
    AgentTaskCreate,
    AgentTaskPatch,
    AgentWorkBegin,
    AgentWorkRenew,
    AgentWorkSubmit,
    AgentWorkTerminal,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    ModelAwareAgentWorkBegin,
    TaskClaimRequest,
    TaskEventCreate,
)
from app.schemas.agent_planning import (
    AgentPlanningCommandContext,
    AgentScheduleCommand,
)
from app.schemas.agent_routing import (
    AgentModelBindingCreate,
    AgentModelBindingDisable,
    AgentModelBindingUpdate,
    AgentModelCatalogCreate,
    AgentModelCatalogDisable,
    AgentModelCatalogUpdate,
    AgentRoutingPreviewCreate,
    ReviewerFeasibilityRequest,
    TaskRoutingAssessmentCommand,
)
from app.schemas.agent_skill_bundle import (
    SkillBundleCatalogResponse,
    SkillBundleManifestResponse,
)
from app.schemas.iteration import (
    IterationCreate,
    IterationPlanningReadinessSummary,
    IterationSummary,
    IterationUpdate,
)
from app.schemas.label import LabelGroupResponse, LabelResponse
from app.schemas.project import (
    ProjectCreate,
    ProjectMilestoneCreateRequest,
    ProjectMilestoneResponse,
    ProjectMilestoneUpdate,
    ProjectResponse,
    ProjectUpdate,
    ProjectUpdateEntryResponse,
)
from app.schemas.release import ReleaseArchiveRequest, ReleaseMoveCheckResponse, ReleaseMoveRequest, ReleaseResponse
from app.schemas.request_source import (
    RequestSourceLinkCreateRequest,
    RequestSourceLinkWithSourceResponse,
    RequestSourceResponse,
)
from app.schemas.saved_view import SavedViewType
from app.schemas.system_settings import SystemSettingsResponse
from app.schemas.template import TemplateType, WorkTemplateResponse
from app.schemas.team import (
    MemberCapacity,
    MemberWorkload,
    TeamMemberProfileResponse,
    TeamMemberProfileCreate,
    TeamMemberProfileUpdate,
    TeamMemberCreate,
    TeamMemberDetailResponse,
    TeamMemberUpdate,
    VacationCreate,
    VacationResponse,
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
    TriageItemStatus,
    TriageItemUpdate,
    TriageSnoozeRequest,
    TriageSourceLinkOutcome,
    TriageTaskDraftRequest,
)
from app.services.agent_profile_catalog_service import AgentProfileCatalogService
from app.schemas.model_card import ModelCardCreate, ModelCardResponse
from app.schemas.supplier_quota import (
    SupplierAccountResponse,
    SupplierCapacityRead,
    SupplierMeasurementResponse,
    SupplierQuotaMeasurement,
)
from app.services.agent_model_catalog_service import AgentModelCatalogService
from app.services.model_card_service import ModelCardService
from app.services.supplier_capacity_service import SupplierCapacityService
from app.services.supplier_quota_service import SupplierQuotaService, read_access
from app.services.agent_planning_service import AgentPlanningService
from app.services.agent_routing_service import AgentRoutingService
from app.services.agent_routing_rollout import (
    AgentRoutingRolloutService,
    AgentRoutingTopologyReadinessStatus,
)
from app.services.agent_service import (
    AgentConflictError,
    AgentService,
    actor_has_scope,
    actor_scopes,
    validate_idempotency_key,
)
from app.services.agent_skill_bundle_service import (
    AgentSkillBundleService,
    SkillBundleArtifactError,
    SkillBundleNotFoundError,
)
from app.services.agent_team_setup_service import AgentTeamSetupService
from app.services.agent_work_service import AgentWorkService
from app.services.assignee_recommendation_service import AssigneeRecommendationService
from app.services.external_link_service import ExternalLinkConflictError, ExternalLinkService
from app.services.iteration_service import IterationService
from app.services.label_service import LabelService
from app.services.project_service import ProjectService
from app.services.release_service import ReleaseService
from app.services.request_source_service import (
    RequestSourceConflictError,
    RequestSourceService,
)
from app.services.saved_view_service import SavedViewService
from app.services.system_settings_service import RuntimeSettingsService
from app.services.task_context_revision_service import (
    TaskContextVersionConflictError,
    lock_task_context,
)
from app.services.pipeline_read_service import PipelineReadService
from app.services.task_service import TaskService
from app.services.template_service import TemplateService
from app.services.team_service import TeamService
from app.services.triage_service import TriageConflictError, TriageService


AGENT_SKILLS_DIR_ENV = "WORKCHORD_AGENT_SKILLS_DIR"
AGENT_SKILL_ARTIFACTS_DIR_ENV = "WORKCHORD_AGENT_SKILL_ARTIFACTS_DIR"
REQUEST_SOURCE_WRITE_MAX_ATTEMPTS = 6
_AGENT_ASSIGNMENT_CREATE_ADAPTER = TypeAdapter(
    ModelAwareAgentTaskAssignmentCreate | AgentTaskAssignmentCreate
)
_AGENT_ASSIGNMENT_UPDATE_ADAPTER = TypeAdapter(
    ModelAwareAgentTaskAssignmentUpdate | AgentTaskAssignmentUpdate
)
_AGENT_WORK_BEGIN_ADAPTER = TypeAdapter(
    ModelAwareAgentWorkBegin | AgentWorkBegin
)


def _dump(value: Any) -> Any:
    """Convert Pydantic, SQLAlchemy-ish, and nested values to JSON-safe data."""
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    if isinstance(value, list | tuple):
        return [_dump(item) for item in value]
    if isinstance(value, dict):
        return {key: _dump(item) for key, item in value.items()}
    if hasattr(value, "isoformat"):
        return value.isoformat()
    return value


def _response(schema: type[BaseModel], value: Any) -> dict[str, Any]:
    """Validate an ORM/service result into a JSON-safe schema response."""
    return schema.model_validate(value).model_dump(mode="json")


def _responses(schema: type[BaseModel], values: Sequence[Any]) -> list[dict[str, Any]]:
    """Validate a sequence of ORM/service results into JSON-safe responses."""
    return [_response(schema, value) for value in values]


def _triage_command_request_hash(payload: dict[str, Any]) -> str:
    """Return a stable fingerprint for a validated MCP triage command."""
    canonical = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _triage_command_context(
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> AgentPlanningCommandContext:
    """Validate complete audit metadata for one durable triage command."""
    key = validate_idempotency_key(idempotency_key, required=True)
    assert key is not None
    return AgentPlanningCommandContext(
        idempotency_key=key,
        rationale=rationale,
        correlation_id=correlation_id,
    )


def _triage_audited_request(
    command: AgentPlanningCommandContext,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """Bind one triage payload fingerprint to its decision context."""
    return {
        "command": {
            "rationale": command.rationale,
            "correlation_id": command.correlation_id,
        },
        "payload": payload,
    }


async def _triage_command_replay(
    db: AsyncSession,
    *,
    actor_id: int,
    operation: str,
    target_type: str,
    target_id: int,
    idempotency_key: str,
    request_payload: dict[str, Any],
) -> dict[str, Any] | None:
    """Return an exact durable receipt or reject non-identical key reuse."""
    result = await db.execute(
        select(AgentIdempotencyRecord).where(
            AgentIdempotencyRecord.actor_id == actor_id,
            AgentIdempotencyRecord.operation == operation,
            AgentIdempotencyRecord.target_type == target_type,
            AgentIdempotencyRecord.target_id == target_id,
            AgentIdempotencyRecord.idempotency_key == idempotency_key,
        )
    )
    record = result.scalar_one_or_none()
    if record is None:
        return None
    request_hash = _triage_command_request_hash(request_payload)
    if not secrets.compare_digest(record.request_hash, request_hash):
        raise AgentConflictError("idempotency_mismatch")
    try:
        receipt = json.loads(record.response_payload)
        response = receipt["response"]
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise AgentConflictError("Idempotent triage command receipt is invalid") from exc
    if not isinstance(response, dict):
        raise AgentConflictError("Idempotent triage command receipt is invalid")
    return response


def _stage_triage_command_receipt(
    db: AsyncSession,
    *,
    actor_id: int,
    operation: str,
    target_type: str,
    target_id: int,
    idempotency_key: str,
    request_payload: dict[str, Any],
    response: dict[str, Any],
    command: AgentPlanningCommandContext | None = None,
) -> None:
    """Stage an actor-attributed exact response in the mutation transaction."""
    receipt: dict[str, Any] = {"response": response}
    if command is not None:
        receipt["audit"] = {
            "actor_id": actor_id,
            "operation": operation,
            "target_type": target_type,
            "target_id": target_id,
            "idempotency_key": idempotency_key,
            "rationale": command.rationale,
            "correlation_id": command.correlation_id,
        }
    db.add(
        AgentIdempotencyRecord(
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=target_id,
            idempotency_key=idempotency_key,
            request_hash=_triage_command_request_hash(request_payload),
            response_payload=json.dumps(
                receipt,
                sort_keys=True,
            ),
        )
    )


async def _stage_triage_command_audit_event(
    db: AsyncSession,
    *,
    actor: AgentActor,
    operation: str,
    triage_item_id: int,
    command: AgentPlanningCommandContext,
) -> None:
    """Append one actor-attributed triage decision to the shared audit ledger."""
    await TaskService(db).record_task_event(
        None,
        "agent_triage_command",
        {
            "operation": operation,
            "triage_item_id": triage_item_id,
            "rationale": command.rationale,
        },
        actor_type="agent",
        actor_id=actor.id,
        correlation_id=command.correlation_id,
        idempotency_key=command.idempotency_key,
    )


async def _stage_context_command_audit_event(
    db: AsyncSession,
    *,
    actor: AgentActor,
    operation: str,
    target_type: str,
    target_id: int,
    command: AgentPlanningCommandContext,
    task_id: int | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    """Append one actor-attributed PM context decision in the mutation transaction."""
    await TaskService(db).record_task_event(
        task_id,
        f"agent_{operation.replace('.', '_')}",
        {
            "operation": operation,
            "target_type": target_type,
            "target_id": target_id,
            "rationale": command.rationale,
            "details": details or {},
        },
        actor_type="agent",
        actor_id=actor.id,
        correlation_id=command.correlation_id,
        idempotency_key=command.idempotency_key,
    )


async def _commit_triage_command(
    db: AsyncSession,
    *,
    actor_id: int,
    operation: str,
    target_type: str,
    target_id: int,
    idempotency_key: str,
    request_payload: dict[str, Any],
    response: dict[str, Any],
) -> dict[str, Any]:
    """Commit mutation and receipt together, recovering a concurrent exact replay."""
    try:
        await commit_or_flush(db)
    except IntegrityError:
        await db.rollback()
        replay = await _triage_command_replay(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=target_id,
            idempotency_key=idempotency_key,
            request_payload=request_payload,
        )
        if replay is None:
            raise
        return replay
    return response


async def _mutate_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    *,
    operation: str,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
    data: BaseModel,
    service_method: str,
) -> dict[str, Any] | None:
    """Lock, mutate, and store one exact actor-attributed triage receipt."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request_payload = _triage_audited_request(
        command,
        {
            "triage_item_id": triage_item_id,
            "payload": data.model_dump(mode="json", exclude_unset=True),
        },
    )
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="triage_item",
        target_id=triage_item_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay

    service = TriageService(db)
    try:
        item = await service.get_by_id(triage_item_id, for_update=True)
        if item is None:
            await db.rollback()
            return None
        replay = await _triage_command_replay(
            db,
            actor_id=actor.id,
            operation=operation,
            target_type="triage_item",
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
        )
        if replay is not None:
            await db.rollback()
            return replay
        mutate = getattr(service, service_method)
        item = await mutate(triage_item_id, data, commit=False)
        if item is None:  # pragma: no cover - protected by locked read
            await db.rollback()
            return None
        response = _response(TriageItemResponse, item)
        await _stage_triage_command_audit_event(
            db,
            actor=actor,
            operation=operation,
            triage_item_id=triage_item_id,
            command=command,
        )
        _stage_triage_command_receipt(
            db,
            actor_id=actor.id,
            operation=operation,
            target_type="triage_item",
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
            command=command,
        )
        return await _commit_triage_command(
            db,
            actor_id=actor.id,
            operation=operation,
            target_type="triage_item",
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
        )
    except Exception:
        await db.rollback()
        raise


def _iteration_project_payload(iteration: Any) -> dict[str, Any] | None:
    """Return compact project scope metadata for an iteration payload."""
    if iteration.project is None:
        return None
    return {
        "id": iteration.project.id,
        "name": iteration.project.name,
        "status": iteration.project.status,
        "health": iteration.project.health,
    }


def _server_version() -> str:
    """Return the installed backend package version without importing the ASGI app."""
    try:
        return package_version("workchord-backend")
    except PackageNotFoundError:
        pyproject = Path(__file__).resolve().parents[1] / "pyproject.toml"
        try:
            with pyproject.open("rb") as stream:
                return str(tomllib.load(stream)["project"]["version"])
        except (OSError, KeyError, TypeError, tomllib.TOMLDecodeError):
            return "unknown"


def _agent_skill_bundle_service() -> AgentSkillBundleService:
    """Return the same validated deployed-release service used by REST."""
    configured = os.getenv(AGENT_SKILL_ARTIFACTS_DIR_ENV) or os.getenv(
        AGENT_SKILLS_DIR_ENV
    )
    return AgentSkillBundleService(Path(configured).expanduser() if configured else None)


def _skill_resource_error(exc: Exception) -> LookupError:
    """Hide deployment paths while preserving a stable MCP not-found boundary."""
    if isinstance(exc, SkillBundleNotFoundError):
        return LookupError("Agent skill version or file was not found")
    return LookupError("Validated agent skill artifacts are unavailable")


async def get_agent_skill_catalog() -> dict[str, Any]:
    """MCP resource handler: return the validated deployed skill catalog."""
    try:
        payload = _agent_skill_bundle_service().catalog_payload()
        return SkillBundleCatalogResponse.model_validate_json(payload.content).model_dump(
            mode="json"
        )
    except (SkillBundleArtifactError, SkillBundleNotFoundError, ValueError) as exc:
        raise _skill_resource_error(exc) from exc


async def get_agent_skill_manifest(
    skill_name: str,
    skill_version: str,
) -> dict[str, Any]:
    """MCP resource handler: return one validated exact-version manifest."""
    try:
        payload = _agent_skill_bundle_service().manifest_payload(
            skill_name, skill_version
        )
        return SkillBundleManifestResponse.model_validate_json(
            payload.content
        ).model_dump(mode="json")
    except (SkillBundleArtifactError, SkillBundleNotFoundError, ValueError) as exc:
        raise _skill_resource_error(exc) from exc


async def get_agent_skill_file(
    skill_name: str,
    skill_version: str,
    requested_path: str,
) -> str:
    """Return one UTF-8 allow-listed file from the validated release archive."""
    try:
        content = _agent_skill_bundle_service().file_payload(
            skill_name, skill_version, requested_path
        ).content
    except (SkillBundleArtifactError, SkillBundleNotFoundError, ValueError) as exc:
        raise _skill_resource_error(exc) from exc
    try:
        return content.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise LookupError("Agent skill file is not UTF-8") from exc


async def get_agent_skill_entrypoint(
    skill_name: str,
    skill_version: str,
) -> str:
    """MCP resource handler: return the validated exact-version SKILL.md."""
    return await get_agent_skill_file(skill_name, skill_version, "SKILL.md")


async def get_agent_skill_reference(
    skill_name: str,
    skill_version: str,
    reference_name: str,
) -> str:
    """Return one direct Markdown reference from a validated role archive."""
    if (
        not reference_name.endswith(".md")
        or "/" in reference_name
        or "\\" in reference_name
        or reference_name in {".", ".."}
    ):
        raise LookupError("Agent skill reference was not found")
    return await get_agent_skill_file(
        skill_name, skill_version, f"references/{reference_name}"
    )


async def list_iterations(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: list iterations."""
    iterations = await IterationService(db).get_all()
    return [
        {
            "id": iteration.id,
            "name": iteration.name,
            "project_id": iteration.project_id,
            "project": _iteration_project_payload(iteration),
            "start_date": iteration.start_date.isoformat(),
            "end_date": iteration.end_date.isoformat(),
        }
        for iteration in iterations
    ]


async def get_iteration(db: AsyncSession, iteration_id: int) -> dict[str, Any] | None:
    """MCP handler: get one iteration."""
    from app.services.calendar_rules import AnnualCalendars

    iteration = await IterationService(db).get_by_id(iteration_id)
    if not iteration:
        return None
    return {
        "id": iteration.id,
        "name": iteration.name,
        "revision": iteration.revision,
        "calendar_id": iteration.calendar_id,
        "additional_calendar_ids": [calendar.id for calendar in iteration.additional_calendars],
        "missing_calendar_years": AnnualCalendars.for_iteration(iteration).missing_years(iteration.start_date, iteration.end_date),
        "project_id": iteration.project_id,
        "project": _iteration_project_payload(iteration),
        "start_date": iteration.start_date.isoformat(),
        "end_date": iteration.end_date.isoformat(),
        "manager_email": iteration.manager_email,
    }


async def get_iteration_plan_readiness(
    db: AsyncSession,
    iteration_id: int,
) -> dict[str, Any] | None:
    """MCP handler: the six plan checkpoints people see on the plan page."""
    summary = await IterationService(db).get_planning_readiness_summary(iteration_id)
    return _response(IterationPlanningReadinessSummary, summary) if summary else None


async def get_iteration_summary(
    db: AsyncSession,
    iteration_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return the vacation-aware iteration summary."""
    summary = await IterationService(db).get_summary(iteration_id)
    return _response(IterationSummary, summary) if summary else None


async def get_iteration_gantt(
    db: AsyncSession,
    iteration_id: int,
) -> dict[str, Any]:
    """MCP handler: return the existing read-only Gantt projection."""
    # Gantt assembly currently lives in the REST adapter rather than a service.
    # Call that implementation so MCP cannot drift by rebuilding schedule math.
    from app.routers.gantt import get_gantt_data

    if await IterationService(db).get_by_id(iteration_id) is None:
        raise LookupError("Iteration not found")
    return _dump(await get_gantt_data(iteration_id, db))


async def list_team_member_profiles(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: list reusable profiles with their advisory skills."""
    profiles = await TeamService(db).list_profiles()
    return _responses(TeamMemberProfileResponse, profiles)


async def get_team_member_profile(
    db: AsyncSession,
    profile_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return one reusable profile with its skills."""
    profile = await TeamService(db).get_profile(profile_id)
    return _response(TeamMemberProfileResponse, profile) if profile else None


async def list_iteration_team(
    db: AsyncSession,
    iteration_id: int,
) -> list[dict[str, Any]]:
    """MCP handler: list iteration capacity owners, profiles, vacations, and active dated adjustments."""
    service = TeamService(db)
    members = await service.get_by_iteration(iteration_id)
    await service.attach_active_adjustments(members)
    return _responses(TeamMemberDetailResponse, members)


async def get_team_member_capacity(
    db: AsyncSession,
    member_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return vacation-aware capacity for one iteration member."""
    capacity = await TeamService(db).calculate_capacity(member_id)
    return _response(MemberCapacity, capacity) if capacity else None


async def get_team_member_workload(
    db: AsyncSession,
    member_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return allocated and free capacity for one member."""
    workload = await TeamService(db).get_workload(member_id)
    return _response(MemberWorkload, workload) if workload else None


async def list_team_member_vacations(
    db: AsyncSession,
    member_id: int,
) -> list[dict[str, Any]] | None:
    """MCP handler: return vacation periods for one iteration member."""
    member = await TeamService(db).get_by_id(member_id)
    if member is None:
        return None
    return _responses(VacationResponse, member.vacations)


async def get_profile_skill_catalog(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: return code-owned advisory capability definitions."""
    return AgentProfileCatalogService(db).catalog()


async def get_agent_profile_presets(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: return reusable agent profile presets."""
    return AgentProfileCatalogService(db).presets()


async def get_agent_routes(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: return the explainable, non-authorizing route index."""
    return AgentProfileCatalogService(db).routes()


async def apply_agent_profile_preset(
    db: AsyncSession,
    actor: AgentActor,
    preset_key: str,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: apply a preset with an exact actor-attributed receipt."""
    command = AgentPlanningCommandContext(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    receipt = await AgentPlanningService(db).apply_profile_preset(
        preset_key,
        actor,
        command=command,
    )
    return receipt.result


def _planning_command_context(
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> AgentPlanningCommandContext:
    """Build the common validated MCP PM-command audit context."""
    return AgentPlanningCommandContext(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )


async def create_planning_project(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one project through the audited PM adapter."""
    receipt = await AgentPlanningService(db).create_project(
        actor,
        ProjectCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_project(
    db: AsyncSession,
    actor: AgentActor,
    project_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one project through the audited PM adapter."""
    receipt = await AgentPlanningService(db).update_project(
        project_id,
        actor,
        ProjectUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_milestone(
    db: AsyncSession,
    actor: AgentActor,
    project_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one audited project milestone."""
    receipt = await AgentPlanningService(db).create_milestone(
        project_id,
        actor,
        ProjectMilestoneCreateRequest.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_milestone(
    db: AsyncSession,
    actor: AgentActor,
    project_id: int,
    milestone_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one audited project-scoped milestone."""
    receipt = await AgentPlanningService(db).update_milestone(
        project_id,
        milestone_id,
        actor,
        ProjectMilestoneUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def delete_planning_milestone(
    db: AsyncSession,
    actor: AgentActor,
    project_id: int,
    milestone_id: int,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: delete one audited project-scoped milestone."""
    receipt = await AgentPlanningService(db).delete_milestone(
        project_id,
        milestone_id,
        actor,
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_task(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one task through the audited decomposition adapter."""
    receipt = await AgentPlanningService(db).create_task(
        iteration_id,
        actor,
        AgentTaskCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def patch_planning_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: patch one task through the audited decomposition adapter."""
    receipt = await AgentPlanningService(db).patch_task(
        task_id,
        actor,
        AgentTaskPatch.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_iteration(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one iteration through the audited PM adapter."""
    receipt = await AgentPlanningService(db).create_iteration(
        actor,
        IterationCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_iteration(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one iteration through the audited PM adapter."""
    receipt = await AgentPlanningService(db).update_iteration(
        iteration_id,
        actor,
        IterationUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_profile(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one reusable team profile."""
    receipt = await AgentPlanningService(db).create_profile(
        actor,
        TeamMemberProfileCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_profile(
    db: AsyncSession,
    actor: AgentActor,
    profile_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one reusable team profile."""
    receipt = await AgentPlanningService(db).update_profile(
        profile_id,
        actor,
        TeamMemberProfileUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_team_member(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: add one capacity owner to an iteration."""
    receipt = await AgentPlanningService(db).create_team_member(
        iteration_id,
        actor,
        TeamMemberCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_team_member(
    db: AsyncSession,
    actor: AgentActor,
    member_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one iteration capacity owner."""
    receipt = await AgentPlanningService(db).update_team_member(
        member_id,
        actor,
        TeamMemberUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def preview_capacity_adjustment(
    db: AsyncSession,
    actor: AgentActor,
    member_id: int,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: show effective capacity for a dated adjustment without recording it."""
    from app.schemas.team import CapacityAdjustmentCommand, CapacityAdjustmentResult
    from app.services.agent_service import require_scope
    from app.services.capacity_adjustments import CapacityAdjustmentService

    require_scope(actor, "team:write")
    result = await CapacityAdjustmentService(db).preview(
        member_id, CapacityAdjustmentCommand.model_validate(payload)
    )
    return CapacityAdjustmentResult.model_validate(result).model_dump(mode="json")


async def preview_iteration_date_move(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: show each person's shortfall for a proposed iteration period without saving it."""
    from app.schemas.iteration import IterationDateMovePreview, IterationDateMoveRequest
    from app.services.agent_service import require_scope
    from app.services.iteration_date_move import IterationDateMoveService

    require_scope(actor, "planning:write")
    result = await IterationDateMoveService(db).preview(
        iteration_id, IterationDateMoveRequest.model_validate(payload)
    )
    return IterationDateMovePreview.model_validate(result).model_dump(mode="json")


async def preview_iteration_import(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int | None,
    import_data: Any,
) -> dict[str, Any]:
    """MCP handler: the exact changes a JSON plan import would make, without writing them."""
    from app.services.agent_service import require_scope
    from app.services.import_review_service import dry_run_import, validate_import_payload

    require_scope(actor, "planning:write")
    validate_import_payload(import_data)
    return await dry_run_import(db, iteration_id, import_data)


async def apply_capacity_adjustment(
    db: AsyncSession,
    actor: AgentActor,
    member_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: record or withdraw dated adjustments on one capacity row."""
    from app.schemas.team import CapacityAdjustmentCommand

    receipt = await AgentPlanningService(db).apply_capacity_adjustment(
        member_id,
        actor,
        CapacityAdjustmentCommand.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def preview_capacity_transfer(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: show every row's effective capacity with a temporary transfer without recording it."""
    from app.schemas.team import CapacityTransferCommand, CapacityTransferResult
    from app.services.agent_service import require_scope
    from app.services.capacity_transfers import CapacityTransferService

    require_scope(actor, "team:write")
    result = await CapacityTransferService(db).preview(CapacityTransferCommand.model_validate(payload))
    return CapacityTransferResult.model_validate(result).model_dump(mode="json")


async def apply_capacity_transfer(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: lend capacity between rows of one person until a return date."""
    from app.schemas.team import CapacityTransferCommand

    receipt = await AgentPlanningService(db).apply_capacity_transfer(
        actor,
        CapacityTransferCommand.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def preview_capacity_transfer_withdrawal(
    db: AsyncSession,
    actor: AgentActor,
    group_token: str,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: show the capacity every row of a transfer gets back without recording it."""
    from app.schemas.team import CapacityTransferResult, CapacityTransferWithdrawal
    from app.services.agent_service import require_scope
    from app.services.capacity_transfers import CapacityTransferService

    require_scope(actor, "team:write")
    result = await CapacityTransferService(db).preview_withdrawal(
        group_token, CapacityTransferWithdrawal.model_validate(payload)
    )
    return CapacityTransferResult.model_validate(result).model_dump(mode="json")


async def withdraw_capacity_transfer(
    db: AsyncSession,
    actor: AgentActor,
    group_token: str,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: return the lent capacity of every row of one transfer together."""
    from app.schemas.team import CapacityTransferWithdrawal

    receipt = await AgentPlanningService(db).withdraw_capacity_transfer(
        group_token,
        actor,
        CapacityTransferWithdrawal.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def get_task_replacement(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any]:
    """MCP handler: read the replacement or supersession disposition a task takes part in."""
    from app.schemas.task_replacement import TaskReplacementResponse
    from app.services.agent_service import require_scope
    from app.services.task_replacement_service import TaskReplacementService

    require_scope(actor, "planning:read")
    result = await TaskReplacementService(db).get(task_id)
    return TaskReplacementResponse.model_validate(result).model_dump(mode="json")


async def record_task_replacement(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: replace an unaccepted task with a fresh one under a recorded owner decision."""
    from app.schemas.task_replacement import TaskReplacementCreate

    receipt = await AgentPlanningService(db).record_task_replacement(
        task_id,
        actor,
        TaskReplacementCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def record_manual_provenance(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: record who executed resolved work delivered outside recorded runs."""
    from app.schemas.manual_provenance import ManualProvenanceWrite

    receipt = await AgentPlanningService(db).record_manual_provenance(
        task_id,
        actor,
        ManualProvenanceWrite.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def get_task_approvals(db: AsyncSession, actor: AgentActor, task_id: int) -> dict[str, Any]:
    """MCP handler: GET /api/tasks/{task_id}/approvals."""
    from app.schemas.task_approval import TaskApprovalsResponse
    from app.services.task_approval_service import TaskApprovalService

    return TaskApprovalsResponse.model_validate(await TaskApprovalService(db).read(task_id)).model_dump(mode="json")


async def record_owner_approval(db: AsyncSession, actor: AgentActor, task_id: int, payload: dict[str, Any],
                                reason: str) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/approvals; ``reason`` is the command reason when the payload has none."""
    from app.schemas.task_approval import TaskApprovalRecord, TaskApprovalWrite
    from app.services.task_approval_service import TaskApprovalService

    data = TaskApprovalWrite.model_validate({**payload, "reason": payload.get("reason") or reason})
    return TaskApprovalRecord.model_validate(await TaskApprovalService(db).record(task_id, data)).model_dump(mode="json")


async def get_task_postponement(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any]:
    """MCP handler: GET /api/tasks/{task_id}/postponement, with each requirement and whether it is met."""
    from app.schemas.task_postponement import TaskPostponementResponse
    from app.services.task_postponement_service import TaskPostponementService

    result = await TaskPostponementService(db).get(task_id)
    return TaskPostponementResponse.model_validate(result).model_dump(mode="json")


async def postpone_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/postpone as an audited planning command."""
    from app.schemas.task_postponement import TaskPostponeRequest

    receipt = await AgentPlanningService(db).postpone_task(
        task_id,
        actor,
        TaskPostponeRequest.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def reactivate_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/reactivate as an audited planning command."""
    from app.schemas.task_postponement import TaskReactivateRequest

    receipt = await AgentPlanningService(db).reactivate_task(
        task_id,
        actor,
        TaskReactivateRequest.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def get_github_reconciliation(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any]:
    """MCP handler: GET /api/tasks/{task_id}/github-reconciliation."""
    from app.schemas.github import GitHubReconciliationResponse
    from app.services.github_reconciliation_service import GitHubReconciliationService

    result = await GitHubReconciliationService(db).view(task_id)
    return GitHubReconciliationResponse.model_validate(result).model_dump(mode="json")


async def run_github_catch_up(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/github-reconciliation/catch-up.

    The service reads every linked pull request from GitHub before it takes any
    lock, then records all observations in one transaction under one task
    revision, and each merge or closure once, so a repeated call refreshes
    rather than duplicates. A provider error is cached on its link and the call
    still succeeds; any other raised error records nothing for any link.
    """
    from app.schemas.github import GitHubReconciliationResponse
    from app.services.github_reconciliation_service import GitHubReconciliationService

    result = await GitHubReconciliationService(db).catch_up(task_id)
    return GitHubReconciliationResponse.model_validate(result).model_dump(mode="json")


async def get_delivery_time(
    db: AsyncSession,
    actor: AgentActor,
    *,
    task_id: Optional[int] = None,
    iteration_id: Optional[int] = None,
) -> dict[str, Any]:
    """MCP handler: GET /api/tasks/{task_id}/delivery-time or /api/iterations/{iteration_id}/delivery-time."""
    from app.services.delivery_time_service import DeliveryTimeService

    if (task_id is None) == (iteration_id is None):
        raise ValueError("Name one task or one iteration.")
    service = DeliveryTimeService(db)
    result = await (service.for_task(task_id) if task_id is not None else service.for_iteration(iteration_id))
    return result.model_dump(mode="json")


async def record_delivery_stages(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/delivery-stages."""
    from app.schemas.delivery_time import DeliveryStagesWrite
    from app.services.delivery_time_service import DeliveryTimeService

    result = await DeliveryTimeService(db).record(task_id, DeliveryStagesWrite.model_validate(payload))
    return result.model_dump(mode="json")


async def list_delivery_dependencies(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> list[dict[str, Any]]:
    """MCP handler: GET /api/tasks/{task_id}/delivery-dependencies."""
    from app.services.delivery_dependency_service import DeliveryDependencyService

    return _dump(await DeliveryDependencyService(db).projection(task_id))


async def add_delivery_dependency(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: POST /api/tasks/{task_id}/delivery-dependencies as an audited planning command."""
    from app.schemas.delivery_dependency import DeliveryDependencyInput

    receipt = await AgentPlanningService(db).add_delivery_dependency(
        task_id,
        actor,
        DeliveryDependencyInput.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def retarget_delivery_dependency(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    edge_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: PATCH /api/tasks/{task_id}/delivery-dependencies/{edge_id} as an audited planning command."""
    from app.schemas.delivery_dependency import DeliveryDependencyRetarget

    receipt = await AgentPlanningService(db).retarget_delivery_dependency(
        task_id,
        edge_id,
        actor,
        DeliveryDependencyRetarget.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_planning_vacation(
    db: AsyncSession,
    actor: AgentActor,
    member_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: add one validated vacation period."""
    receipt = await AgentPlanningService(db).create_vacation(
        member_id,
        actor,
        VacationCreate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_planning_vacation(
    db: AsyncSession,
    actor: AgentActor,
    vacation_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one validated vacation period."""
    receipt = await AgentPlanningService(db).update_vacation(
        vacation_id,
        actor,
        VacationUpdate.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def preview_planning_schedule(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: preview schedule changes in a rolled-back savepoint."""
    receipt = await AgentPlanningService(db).preview_schedule(
        iteration_id,
        actor,
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def apply_planning_schedule(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: apply a schedule using exact task-version tokens."""
    receipt = await AgentPlanningService(db).apply_schedule(
        iteration_id,
        actor,
        AgentScheduleCommand.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def _task_rows(db: AsyncSession, service: TaskService, tasks) -> list[dict[str, Any]]:
    """Task responses as JSON, each naming the owner's approvals its start waits for at any depth."""
    from app.services import task_approval_service
    from app.services.accepted_prerequisites import response_tree
    responses = [service.task_to_response(task) for task in tasks]
    await task_approval_service.annotate(db, response_tree(responses))
    return [response.model_dump(mode="json") for response in responses]


async def search_tasks(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: Optional[int] = None,
    query: Optional[str] = None,
) -> list[dict[str, Any]]:
    """MCP handler: search tasks by title/description."""
    service = AgentService(db)
    tasks = await service.list_ready_tasks(actor, iteration_id=iteration_id, limit=200)
    query_lower = query.lower() if query else None
    if query_lower:
        tasks = [
            task for task in tasks
            if query_lower in task.title.lower()
            or (task.description and query_lower in task.description.lower())
        ]
    return await _task_rows(db, service.task_service, tasks)


async def get_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any] | None:
    """MCP handler: get task details."""
    service = AgentService(db)
    task = await service.task_service.get_by_id(task_id)
    if task is None:
        return None
    from app.services.task_routing_service import routing_check_on_read
    from app.services import task_approval_service
    response = service.task_service.task_to_response(task)
    response.routing_check = await routing_check_on_read(db, task)
    await task_approval_service.annotate(db, [response])
    return response.model_dump(mode="json")


async def get_task_context(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return task plus timeline context."""
    service = AgentService(db)
    task = await service.task_service.get_by_id(task_id)
    if not task:
        return None
    timeline = await service.get_task_timeline(task_id)
    row, = await _task_rows(db, service.task_service, [task])
    return {
        "task": row,
        "timeline": timeline,
    }


async def get_agent_capabilities(
    db: AsyncSession,
    actor: AgentActor,
) -> dict[str, Any]:
    """MCP handler: return the authenticated v1 compatibility handshake."""
    recommended: dict[str, str] = {}
    catalog_version: str | None = None
    if db is None:
        rollout_status = AgentRoutingRolloutService().status()
    else:
        topology_readiness = await AgentTeamSetupService(
            db
        ).routing_readiness(actor)
        rollout_status = (
            AgentRoutingRolloutService()
            if topology_readiness.status
            == AgentRoutingTopologyReadinessStatus.UNAVAILABLE
            else AgentRoutingRolloutService(
                topology_readiness=topology_readiness
            )
        ).status()
    features = agent_contract_features(
        include_skill_bundles=False,
        model_aware_routing_mode=rollout_status.effective_mode.value,
    )
    from app.services.task_domain_service import domain_capabilities
    features.extend((await domain_capabilities(db))["features"])
    catalog_url: str | None = None
    discovery_url: str | None = None
    settings = get_settings()
    if settings.agent_skill_bundles_public or actor_has_scope(actor, "skills:read"):
        try:
            catalog = SkillBundleCatalogResponse.model_validate(
                await get_agent_skill_catalog()
            )
            catalog_version = catalog.catalog_version
            for entry in catalog.skills:
                recommended[entry.role] = f"{entry.name}@{entry.version}"
            features.append("skill-bundles-v1")
            catalog_url = f"{settings.api_prefix.rstrip('/')}/agent/skill-bundles"
            discovery_url = "/.well-known/workchord-agent-skills.json"
        except LookupError:
            # The authenticated runtime contract remains useful when optional
            # release artifacts were not copied into this deployment.
            recommended = {}
    service = AgentWorkService(db)
    response = AgentCapabilitiesResponse(
        server_version=_server_version(),
        api_contract="workchord-agent/v1",
        actor=service.actor_response(actor),
        scopes=actor_scopes(actor),
        lease_limits={
            "minimum_seconds": 60,
            "default_seconds": 3600,
            "maximum_seconds": 86400,
        },
        features=features,
        recommended_skills=recommended,
        lifecycle_actions=[
            "assign",
            "reorder",
            "begin",
            "renew",
            "submit",
            "fail",
            "verify",
            "rework",
            "recover",
            "report",
            "report_discovery",
        ],
        skill_catalog_version=catalog_version,
        skill_catalog_url=catalog_url,
        skill_discovery_url=discovery_url,
        model_aware_routing=rollout_status.as_dict(),
        access_notice=db_project_access_notice(db),
    )
    return response.model_dump(mode="json")


async def get_agent_team_topology(
    db: AsyncSession,
    actor: AgentActor,
) -> dict[str, Any]:
    """MCP handler: return team members and runtime references for the caller's topology."""
    topology = await AgentTeamSetupService(db).topology(actor)
    return topology.model_dump(mode="json")


async def get_agent_team_setup_status(
    db: AsyncSession,
    actor: AgentActor,
) -> dict[str, Any]:
    """MCP handler: return the caller's backend-derived topology status."""
    status = await AgentTeamSetupService(db).status(actor)
    return with_access_notice(status, db.info.get("authority")).model_dump(mode="json")


async def list_agent_actor_roster(
    db: AsyncSession,
    actor: AgentActor,
    *,
    include_disabled: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: return secret-free enabled actor dispatch metadata."""
    return _dump(
        await AgentWorkService(db).list_actor_roster(
            actor,
            include_disabled=include_disabled,
        )
    )


async def list_agent_model_catalog(
    db: AsyncSession,
    actor: AgentActor,
    *,
    include_disabled: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: list provider-neutral secret-free model declarations."""

    return _dump(
        await AgentModelCatalogService(db).list_catalog(
            actor,
            include_disabled=include_disabled,
        )
    )


async def get_agent_model_catalog_entry(
    db: AsyncSession,
    actor: AgentActor,
    catalog_key: str,
) -> dict[str, Any]:
    """MCP handler: read one stable model catalog entry."""

    return _dump(
        await AgentModelCatalogService(db).get_catalog(
            actor,
            catalog_key.strip().lower(),
        )
    )


async def list_agent_model_bindings(
    db: AsyncSession,
    actor: AgentActor,
    *,
    actor_id: int | None = None,
    include_disabled: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: list secret-free actor model bindings."""

    return _dump(
        await AgentModelCatalogService(db).list_bindings(
            actor,
            actor_id=actor_id,
            include_disabled=include_disabled,
        )
    )


async def get_agent_model_binding(
    db: AsyncSession,
    actor: AgentActor,
    binding_id: int,
) -> dict[str, Any]:
    """MCP handler: read one current or historical model binding."""

    return _dump(
        await AgentModelCatalogService(db).get_binding(actor, binding_id)
    )


async def report_supplier_quota(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: record the usage the agent's harness shows, as the REST measurement does."""

    result = await SupplierQuotaService(db).record_measurement(
        actor, SupplierQuotaMeasurement.model_validate(payload)
    )
    return SupplierMeasurementResponse.model_validate(result).model_dump(mode="json")


async def get_supplier_quota(
    db: AsyncSession,
    actor: AgentActor,
    account_id: int | None = None,
) -> Any:
    """MCP handler: one supplier account, or every account, with the REST read's visibility."""

    service = SupplierQuotaService(db)
    access = read_access(db.info.get("authority"))
    if account_id is not None:
        view = await service.get_account(account_id, access=access)
        return SupplierAccountResponse.model_validate(view).model_dump(mode="json")
    return [
        SupplierAccountResponse.model_validate(view).model_dump(mode="json")
        for view in await service.list_accounts(access=access)
    ]


async def get_model_capacity(
    db: AsyncSession,
    actor: AgentActor,
    *,
    account_id: int | None = None,
    catalog_key: str | None = None,
    actor_id: int | None = None,
) -> dict[str, Any]:
    """MCP handler: what each model and bound agent can still take, as GET /supplier-capacity."""

    authority = db.info.get("authority")
    access = read_access(authority, worker_ok=True)
    result = await SupplierCapacityService(db).read(
        account_id=account_id,
        catalog_key=catalog_key,
        actor_id=actor_id,
        access=access,
        viewer_id=actor.id if access == "worker" else None,
    )
    return SupplierCapacityRead.model_validate(result).model_dump(mode="json")


async def list_model_cards(
    db: AsyncSession,
    actor: AgentActor,
    *,
    provider: str | None = None,
    domain: str | None = None,
    modality: str | None = None,
    max_input_price: Decimal | None = None,
    max_output_price: Decimal | None = None,
    catalog_key: str | None = None,
    include_retired: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: list model cards with the REST filters."""

    cards = await ModelCardService(db).list_cards(
        actor,
        provider=provider,
        domain=domain,
        modality=modality,
        max_input_price=max_input_price,
        max_output_price=max_output_price,
        catalog_key=catalog_key,
        include_retired=include_retired,
    )
    return [ModelCardResponse.model_validate(card).model_dump(mode="json") for card in cards]


async def get_model_card(db: AsyncSession, actor: AgentActor, card_key: str) -> dict[str, Any]:
    """MCP handler: one model card by key, retired or not."""

    card = await ModelCardService(db).get_card(actor, card_key.strip().lower())
    return ModelCardResponse.model_validate(card).model_dump(mode="json")


async def create_model_card(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: add a model card at revision 1 (catalog:write)."""

    receipt = await ModelCardService(db).create(
        actor,
        ModelCardCreate.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


def _model_command(
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> AgentPlanningCommandContext:
    return AgentPlanningCommandContext(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )


async def get_task_routing_assessment(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> dict[str, Any]:
    """MCP handler: read the current task-version-bound routing assessment."""
    state = await AgentRoutingService(db).get_assessment_state(task_id, actor)
    return state.model_dump(mode="json")


async def list_task_routing_assessments(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    *,
    limit: int = 100,
) -> dict[str, Any]:
    """MCP handler: list bounded append-only routing-assessment history."""
    history = await AgentRoutingService(db).list_assessments(
        task_id,
        actor,
        limit=limit,
    )
    return history.model_dump(mode="json")


async def create_task_routing_assessment(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: append one audited task routing assessment."""
    receipt = await AgentRoutingService(db).create_assessment(
        task_id,
        actor,
        TaskRoutingAssessmentCommand.model_validate(payload),
        command=_planning_command_context(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def get_reviewer_feasibility(db: AsyncSession, actor: AgentActor, task_id: int, **fields) -> dict[str, Any]:
    """Read the same scoped, non-authorizing reviewer check as REST."""
    result = await AgentRoutingService(db).reviewer_feasibility(
        task_id, actor, ReviewerFeasibilityRequest.model_validate(fields))
    return result.model_dump(mode="json")


async def preview_task_routing(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: preview exact eligible actor/model-binding candidates."""
    preview = await AgentRoutingService(db).preview_task_routing(
        task_id,
        actor,
        AgentRoutingPreviewCreate.model_validate(payload),
    )
    return preview.model_dump(mode="json")


async def create_agent_model_catalog_entry(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: create one operator-owned model declaration."""

    receipt = await AgentModelCatalogService(db).create_catalog(
        actor,
        AgentModelCatalogCreate.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_agent_model_catalog_entry(
    db: AsyncSession,
    actor: AgentActor,
    catalog_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one model declaration behind its revision."""

    receipt = await AgentModelCatalogService(db).update_catalog(
        catalog_id,
        actor,
        AgentModelCatalogUpdate.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def disable_agent_model_catalog_entry(
    db: AsyncSession,
    actor: AgentActor,
    catalog_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: soft-disable one model declaration."""

    receipt = await AgentModelCatalogService(db).disable_catalog(
        catalog_id,
        actor,
        AgentModelCatalogDisable.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_agent_model_binding(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: bind an actor to one catalog entry."""

    receipt = await AgentModelCatalogService(db).create_binding(
        actor,
        AgentModelBindingCreate.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def update_agent_model_binding(
    db: AsyncSession,
    actor: AgentActor,
    binding_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: update one actor binding behind its revision."""

    receipt = await AgentModelCatalogService(db).update_binding(
        binding_id,
        actor,
        AgentModelBindingUpdate.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def disable_agent_model_binding(
    db: AsyncSession,
    actor: AgentActor,
    binding_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: soft-disable one actor binding."""

    receipt = await AgentModelCatalogService(db).disable_binding(
        binding_id,
        actor,
        AgentModelBindingDisable.model_validate(payload),
        command=_model_command(
            idempotency_key=idempotency_key,
            rationale=rationale,
            correlation_id=correlation_id,
        ),
    )
    return receipt.model_dump(mode="json")


async def create_agent_assignment(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: Optional[str] = None,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: dispatch one task to an exact actor."""
    service = AgentWorkService(db)
    assignment = await service.create_assignment(
        actor,
        _AGENT_ASSIGNMENT_CREATE_ADAPTER.validate_python(payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return assignment.model_dump(mode="json")


async def list_agent_assignments(
    db: AsyncSession,
    actor: AgentActor,
    *,
    task_id: Optional[int] = None,
    actor_id: Optional[int] = None,
    purpose: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 200,
) -> list[dict[str, Any]]:
    """MCP handler: list durable assignments within the authorized queue boundary."""
    assignments = await AgentWorkService(db).list_assignments(
        actor,
        task_id=task_id,
        actor_id=actor_id,
        purpose=purpose,
        state=state,
        limit=limit,
    )
    return [assignment.model_dump(mode="json") for assignment in assignments]


async def list_agent_assignments_page(
    db: AsyncSession,
    actor: AgentActor,
    *,
    task_id: Optional[int] = None,
    actor_id: Optional[int] = None,
    purpose: Optional[str] = None,
    state: Optional[str] = None,
    limit: int = 200,
    cursor: Optional[str] = None,
) -> dict[str, Any]:
    """MCP handler: one page, ordered by assignment id, with a next cursor."""
    if not 1 <= limit <= 500:
        raise ValueError("limit must be between 1 and 500")
    page = await AgentWorkService(db).list_assignments_page(
        actor,
        task_id=task_id,
        actor_id=actor_id,
        purpose=purpose,
        state=state,
        limit=limit,
        cursor=cursor,
    )
    return {
        "items": [item.model_dump(mode="json") for item in page["items"]],
        "has_more": page["has_more"],
        "next_cursor": page["next_cursor"],
    }


async def update_agent_assignment(
    db: AsyncSession,
    actor: AgentActor,
    assignment_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: Optional[str] = None,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: reassign, reorder, defer, or cancel queued work."""
    service = AgentWorkService(db)
    assignment = await service.update_assignment(
        assignment_id,
        actor,
        _AGENT_ASSIGNMENT_UPDATE_ADAPTER.validate_python(payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return assignment.model_dump(mode="json")


async def get_my_work(
    db: AsyncSession,
    actor: AgentActor,
    *,
    limit: int = 20,
    cursor: Optional[str] = None,
) -> dict[str, Any]:
    """MCP handler: return the authoritative current/next work decision."""
    decision = await AgentWorkService(db).get_work(actor, limit=limit, cursor=cursor)
    return decision.model_dump(mode="json")


async def list_my_claims(
    db: AsyncSession,
    actor: AgentActor,
) -> list[dict[str, Any]]:
    """MCP handler: list claims currently owned by this actor."""
    return _dump(await AgentWorkService(db).list_my_claims(actor))


async def list_my_runs(
    db: AsyncSession,
    actor: AgentActor,
    *,
    limit: int = 50,
) -> list[dict[str, Any]]:
    """MCP handler: list recent runs owned by this actor."""
    return _dump(await AgentWorkService(db).list_my_runs(actor, limit=limit))


async def get_complete_task_context(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    *,
    assignment_id: Optional[int] = None,
) -> dict[str, Any]:
    """MCP handler: return assignment-bound brief, dependencies, and timeline."""
    context = await AgentWorkService(db).get_task_context(
        actor,
        task_id,
        assignment_id=assignment_id,
    )
    return context.model_dump(mode="json")


async def begin_my_work(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
) -> dict[str, Any]:
    """MCP handler: atomically accept, claim, run, and activate assigned work."""
    result = await AgentWorkService(db).begin(
        actor,
        _AGENT_WORK_BEGIN_ADAPTER.validate_python(payload),
        idempotency_key=idempotency_key,
    )
    return result.model_dump(mode="json")


async def renew_my_work(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
) -> dict[str, Any]:
    """MCP handler: renew the current assignment fence and run heartbeat."""
    result = await AgentWorkService(db).renew_work(
        actor,
        AgentWorkRenew(**payload),
        idempotency_key=idempotency_key,
    )
    return result.model_dump(mode="json")


async def report_discovery(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
) -> dict[str, Any]:
    """MCP handler: report claim-bound out-of-scope work to Triage."""
    result = await AgentWorkService(db).report_discovery(
        actor,
        AgentDiscoveryTriageCreate(**payload),
        idempotency_key=idempotency_key,
    )
    return result.model_dump(mode="json")


async def submit_my_work(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
) -> dict[str, Any]:
    """MCP handler: atomically submit, resolve, fulfill, and release work."""
    result = await AgentWorkService(db).submit(
        actor,
        AgentWorkSubmit(**payload),
        idempotency_key=idempotency_key,
    )
    return result.model_dump(mode="json")


async def fail_my_work(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
) -> dict[str, Any]:
    """MCP handler: atomically fail/cancel work and signal recovery."""
    result = await AgentWorkService(db).fail(
        actor,
        AgentWorkTerminal(**payload),
        idempotency_key=idempotency_key,
    )
    return result.model_dump(mode="json")


async def get_my_reviews(
    db: AsyncSession,
    actor: AgentActor,
    *,
    limit: int = 50,
    cursor: Optional[str] = None,
) -> dict[str, Any]:
    """MCP handler: return this actor's verification-purpose assignments."""
    result = await AgentWorkService(db).get_reviews(
        actor,
        limit=limit,
        cursor=cursor,
    )
    return result.model_dump(mode="json")


async def declare_review_harness_session(
    db: AsyncSession,
    actor: AgentActor,
    assignment_id: int,
    harness: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: declare the runtime session a verifier reviews in."""
    from app.schemas.agent import AgentHarnessSession

    result = await AgentWorkService(db).declare_review_harness_session(
        actor, assignment_id, AgentHarnessSession.model_validate(harness)
    )
    return result.model_dump(mode="json")


async def declare_run_harness_session(
    db: AsyncSession,
    actor: AgentActor,
    run_id: int,
    harness: dict[str, Any],
) -> dict[str, Any]:
    """MCP handler: declare a runtime session the owning actor works in while its run is running."""
    from app.schemas.agent import AgentHarnessSession

    result = await AgentService(db).declare_run_harness_session(
        run_id, actor, AgentHarnessSession.model_validate(harness)
    )
    return result.model_dump(mode="json")


async def submit_review_verdict(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: record an independent pass/reject verdict."""
    result = await AgentWorkService(db).review(
        actor,
        AgentReviewVerdict(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def get_merge_approval(db: AsyncSession, actor: AgentActor, assignment_id: int) -> dict[str, Any]:
    """MCP handler: read this reviewer's latest merge approval for one review assignment."""
    return (await AgentWorkService(db).get_merge_approval(actor, assignment_id)).model_dump(mode="json")


async def close_review_after_merge(
    db: AsyncSession, actor: AgentActor, payload: dict[str, Any], *, idempotency_key: str, rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: close the task from a pending merge approval once the merge is verified."""
    from app.schemas.agent import AgentMergeClose
    result = await AgentWorkService(db).close_after_merge(
        actor, AgentMergeClose(**payload), idempotency_key=idempotency_key, rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def list_agent_recovery_tasks(
    db: AsyncSession,
    actor: AgentActor,
    *,
    limit: int = 50,
    cursor: Optional[str] = None,
) -> dict[str, Any]:
    """MCP handler: list active tasks with no valid live execution owner."""
    service = AgentWorkService(db)
    result = await service.list_recovery_tasks(
        actor,
        limit=limit,
        cursor=cursor,
    )
    return result.model_dump(mode="json")


async def requeue_agent_recovery(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: reconcile stale ownership and dispatch recovery work."""
    result = await AgentWorkService(db).requeue_recovery(
        actor,
        task_id,
        AgentRecoveryRequeue(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def estimate_agent_retained_work(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """Review remaining delivery effort against an exact released run."""
    result = await AgentWorkService(db).estimate_retained_work(
        actor,
        task_id,
        AgentRetainedEstimate(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def release_agent_recovery(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: end stale ownership and leave the task active and unowned."""
    result = await AgentWorkService(db).release_recovery(
        actor,
        task_id,
        AgentRecoveryRelease(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def drain_agent_actor(
    db: AsyncSession,
    actor: AgentActor,
    actor_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: cancel one actor's queued assignments and release its stale runs."""
    result = await AgentWorkService(db).drain_actor(
        actor,
        actor_id,
        AgentActorDrain(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return result.model_dump(mode="json")


async def get_agent_pipeline(
    db: AsyncSession,
    actor: AgentActor,
) -> dict[str, list[dict[str, Any]]]:
    """MCP handler: return the full PM supervision pipeline."""
    pipeline = await AgentService(db).get_pipeline()
    return {
        key: [task.model_dump(mode="json") for task in tasks]
        for key, tasks in pipeline.items()
    }


async def get_agent_pipeline_page(
    db: AsyncSession,
    query: AgentPipelinePageQuery | None = None,
) -> AgentPipelinePage:
    return await PipelineReadService(db, TaskService(db)).page(query or AgentPipelinePageQuery())


async def get_execution_usage(db: AsyncSession, actor: AgentActor, run_id: int):
    result = await ExecutionUsageService(db).latest(actor, run_id)
    return result.model_dump(mode="json") if result else None


async def record_execution_usage(db: AsyncSession, actor: AgentActor, run_id: int, payload: dict[str, Any]):
    result = await ExecutionUsageService(db).write(actor, run_id, ExecutionUsageWrite.model_validate(payload))
    return result.model_dump(mode="json")


async def get_execution_usage_summary(db: AsyncSession, actor: AgentActor, *, project_id=None, iteration_id=None,
    lookback_days=30, budget_amount=None, budget_currency=None):
    from decimal import Decimal
    from app.services.agent_service import actor_has_scope, AgentPermissionError
    if not any(actor_has_scope(actor, scope) for scope in ("tasks:read", "planning:read", "admin")):
        raise AgentPermissionError("The actor cannot read execution usage summaries")
    amount = TypeAdapter(Decimal).validate_python(budget_amount) if budget_amount is not None else None
    result = await ExecutionUsageService(db).summary(project_id=project_id, iteration_id=iteration_id,
        lookback_days=lookback_days, budget_amount=amount, budget_currency=budget_currency)
    return result.model_dump(mode="json")


async def get_agent_run_detail(
    db: AsyncSession,
    actor: AgentActor,
    run_id: int,
) -> dict[str, Any] | None:
    """MCP handler: return one run and its chronological events."""
    service = AgentService(db)
    run = await service.get_run(run_id)
    if run is None:
        return None
    from app.services.agent_run_read_service import run_harness_sessions

    sessions = await run_harness_sessions(db, [run])
    base = AgentWorkService.run_response(run, sessions[run.id]).model_dump()
    events = [
        AgentRunEventResponse(
            id=event.id,
            run_id=event.run_id,
            event_type=event.event_type,
            message=event.message,
            payload=service.event_to_payload(event.payload),
            trace_id=event.trace_id,
            span_id=event.span_id,
            correlation_id=event.correlation_id,
            idempotency_key=event.idempotency_key,
            created_at=event.created_at,
        )
        for event in run.events
    ]
    return AgentRunDetailResponse(**base, events=events).model_dump(mode="json")


async def get_task_timeline(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
) -> list[dict[str, Any]] | None:
    """MCP handler: return only the merged task timeline."""
    context = await get_task_context(db, actor, task_id)
    return context["timeline"] if context else None


async def list_ready_tasks(
    db: AsyncSession,
    actor: AgentActor,
    **filters: Any,
) -> list[dict[str, Any]]:
    """MCP handler: list ready tasks."""
    service = AgentService(db)
    tasks = await service.list_ready_tasks(actor, **filters)
    return await _task_rows(db, service.task_service, tasks)


async def claim_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    lease_seconds: int = 3600,
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: claim a task."""
    service = AgentService(db)
    task = await service.claim_task(
        task_id,
        actor,
        TaskClaimRequest(lease_seconds=lease_seconds),
        idempotency_key=idempotency_key,
    )
    return service.task_service.task_to_response(task).model_dump(mode="json") if task else None


async def renew_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    lease_seconds: int = 3600,
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: renew a task claim."""
    service = AgentService(db)
    task = await service.renew_claim(
        task_id,
        actor,
        TaskClaimRequest(lease_seconds=lease_seconds),
        idempotency_key=idempotency_key,
    )
    return service.task_service.task_to_response(task).model_dump(mode="json") if task else None


async def release_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: release a task."""
    service = AgentService(db)
    task = await service.release_claim(task_id, actor, idempotency_key=idempotency_key)
    return service.task_service.task_to_response(task).model_dump(mode="json") if task else None


async def create_task(
    db: AsyncSession,
    actor: AgentActor,
    iteration_id: int,
    payload: dict[str, Any],
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: create a task."""
    service = AgentService(db)
    task = await service.create_task(
        iteration_id,
        actor,
        AgentTaskCreate(**payload),
        idempotency_key=idempotency_key,
    )
    return task.model_dump(mode="json")


async def update_task(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: update a task."""
    from app.mutation_versions import require_mutation_revision
    require_mutation_revision(db, payload.get("expected_version"), field="expected_version", resource="task", resource_id=task_id)
    service = AgentService(db)
    task = await service.patch_task(
        task_id,
        actor,
        AgentTaskPatch(**payload),
        idempotency_key=idempotency_key,
    )
    return task.model_dump(mode="json") if task else None


async def append_task_event(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    payload: dict[str, Any],
    idempotency_key: Optional[str] = None,
) -> dict[str, Any] | None:
    """MCP handler: append a task event."""
    service = AgentService(db)
    event = await service.append_task_event(
        task_id,
        actor,
        TaskEventCreate(**payload),
        idempotency_key=idempotency_key,
    )
    if not event:
        return None
    return {
        "id": event.id,
        "task_id": event.task_id,
        "event_type": event.event_type,
        "payload": service.event_to_payload(event.payload),
        "created_at": event.created_at.isoformat(),
    }


async def start_agent_run(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    idempotency_key: Optional[str] = None,
) -> dict[str, Any]:
    """MCP handler: start an agent run."""
    service = AgentService(db)
    run = await service.start_run(actor, AgentRunCreate(**payload), idempotency_key)
    return service._run_payload(run)


async def append_run_event(
    db: AsyncSession,
    actor: AgentActor,
    run_id: int,
    payload: dict[str, Any],
) -> dict[str, Any] | None:
    """MCP handler: append an event to an agent run."""
    service = AgentService(db)
    event = await service.append_run_event(run_id, actor, AgentRunEventCreate(**payload))
    if not event:
        return None
    return {
        "id": event.id,
        "run_id": event.run_id,
        "event_type": event.event_type,
        "message": event.message,
        "payload": service.event_to_payload(event.payload),
        "trace_id": event.trace_id,
        "span_id": event.span_id,
        "correlation_id": event.correlation_id,
        "idempotency_key": event.idempotency_key,
        "created_at": event.created_at.isoformat(),
    }


async def finish_agent_run(
    db: AsyncSession,
    actor: AgentActor,
    run_id: int,
    payload: dict[str, Any],
) -> dict[str, Any] | None:
    """MCP handler: finish an agent run."""
    service = AgentService(db)
    run = await service.finish_run(run_id, actor, AgentRunFinish(**payload))
    return service._run_payload(run) if run else None


async def list_projects(db: AsyncSession) -> list[dict[str, Any]]:
    """MCP handler: list projects."""
    projects = await ProjectService(db).list_projects()
    return _responses(ProjectResponse, projects)


async def get_project(db: AsyncSession, project_id: int) -> dict[str, Any] | None:
    """MCP handler: get one project."""
    project = await ProjectService(db).get_by_id(project_id)
    return _response(ProjectResponse, project) if project else None


async def get_project_summary(db: AsyncSession, project_id: int) -> dict[str, Any] | None:
    """MCP handler: get project progress summary."""
    summary = await ProjectService(db).get_summary(project_id)
    return summary.model_dump(mode="json") if summary else None


async def list_project_milestones(
    db: AsyncSession, project_id: int
) -> list[dict[str, Any]] | None:
    """MCP handler: list one project's roadmap milestones."""
    milestones = await ProjectService(db).list_milestones(project_id)
    return (
        _responses(ProjectMilestoneResponse, milestones)
        if milestones is not None
        else None
    )


async def get_project_milestone(
    db: AsyncSession, project_id: int, milestone_id: int
) -> dict[str, Any] | None:
    """MCP handler: read one project-scoped milestone."""
    milestone = await ProjectService(db).get_milestone_for_project(
        project_id, milestone_id
    )
    return _response(ProjectMilestoneResponse, milestone) if milestone else None


async def list_project_updates(
    db: AsyncSession,
    project_id: int,
) -> list[dict[str, Any]] | None:
    """MCP handler: list append-only project status updates."""
    updates = await ProjectService(db).list_project_updates(project_id)
    return _responses(ProjectUpdateEntryResponse, updates) if updates is not None else None


async def create_agent_project_update(
    db: AsyncSession,
    actor: AgentActor,
    project_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: append an attributed, evidence-backed project update."""
    response = await AgentWorkService(db).create_project_update(
        actor,
        project_id,
        AgentProjectUpdateCreate(**payload),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    return response.model_dump(mode="json")


async def list_project_tasks(db: AsyncSession, project_id: int, status: Optional[str] = None) -> list[dict[str, Any]] | None:
    """MCP handler: list tasks linked to a project, or those shown in one state.

    ``status`` is a displayed state: planned, active, resolved, closed, postponed, canceled or
    superseded. With it the result is a flat list of the tasks at any depth shown in that state.
    """
    if status is not None:
        from app.services.task_display_state import validate_state_filter
        validate_state_filter(status)
    tasks = await ProjectService(db).get_tasks(project_id, status)
    if tasks is None:
        return None
    return await _task_rows(db, TaskService(db), tasks)


async def list_triage_items(
    db: AsyncSession,
    active: Optional[bool] = True,
    statuses: Optional[list[str]] = None,
    q: Optional[str] = None,
    source: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    needs_details: Optional[bool] = None,
    labels: Optional[list[str]] = None,
) -> list[dict[str, Any]]:
    """MCP handler: list triage items, with the same filters as GET /triage."""
    normalized_statuses = [TriageItemStatus(status) for status in statuses] if statuses else None
    items = await TriageService(db).list_items(
        active=active,
        statuses=normalized_statuses,
        q=q,
        source=source,
        needs_details=needs_details,
        labels=labels,
        limit=limit,
        offset=offset,
    )
    return _responses(TriageItemResponse, items)


async def get_triage_item(db: AsyncSession, triage_item_id: int) -> dict[str, Any] | None:
    """MCP handler: get a triage item."""
    item = await TriageService(db).get_by_id(triage_item_id)
    return _response(TriageItemResponse, item) if item else None


async def create_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: idempotently create a PM-controlled triage item."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    actor_id = actor.id
    data = TriageItemCreate(**payload)
    request_payload = _triage_audited_request(
        command,
        {"triage_item": data.model_dump(mode="json")},
    )
    operation = "triage.create"
    target_type = "triage_collection"
    target_id = 0
    replay = await _triage_command_replay(
        db,
        actor_id=actor_id,
        operation=operation,
        target_type=target_type,
        target_id=target_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay

    await TriageService(db).require_filing_details(data, agent_filed=True)
    try:
        item = await TriageService(db).create(data, commit=False)
        response = _response(TriageItemResponse, item)
        await _stage_triage_command_audit_event(
            db,
            actor=actor,
            operation=operation,
            triage_item_id=item.id,
            command=command,
        )
        _stage_triage_command_receipt(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=target_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
            command=command,
        )
        return await _commit_triage_command(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=target_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
        )
    except Exception:
        await db.rollback()
        raise


async def classify_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: idempotently persist one advisory classification receipt."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    actor_id = actor.id
    request_payload = _triage_audited_request(
        command,
        {"triage_item_id": triage_item_id},
    )
    operation = "triage.classify"
    target_type = "triage_item"
    replay = await _triage_command_replay(
        db,
        actor_id=actor_id,
        operation=operation,
        target_type=target_type,
        target_id=triage_item_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay

    try:
        suggestion = await TriageService(db).classify_item(
            triage_item_id,
            commit=False,
        )
        if suggestion is None:
            await db.rollback()
            return None
        response = _response(TriageClassificationSuggestionResponse, suggestion)
        await _stage_triage_command_audit_event(
            db,
            actor=actor,
            operation=operation,
            triage_item_id=triage_item_id,
            command=command,
        )
        _stage_triage_command_receipt(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
            command=command,
        )
        return await _commit_triage_command(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
        )
    except Exception:
        await db.rollback()
        raise


async def draft_triage_task(
    db: AsyncSession,
    triage_item_id: int,
    payload: Optional[dict[str, Any]] = None,
) -> dict[str, Any] | None:
    """MCP handler: draft transient task details for triage conversion."""
    draft = await TriageService(db).draft_task(
        triage_item_id,
        TriageTaskDraftRequest(**(payload or {})),
    )
    return draft.model_dump(mode="json") if draft else None


async def update_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Idempotently update editable triage metadata."""
    return await _mutate_triage_item(
        db,
        actor,
        triage_item_id,
        operation="triage.update",
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
        data=TriageItemUpdate(**payload),
        service_method="update",
    )


async def accept_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Idempotently accept one triage item."""
    return await _mutate_triage_item(
        db,
        actor,
        triage_item_id,
        operation="triage.accept",
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
        data=TriageActionRequest(**payload),
        service_method="accept",
    )


async def decline_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Idempotently decline one triage item."""
    return await _mutate_triage_item(
        db,
        actor,
        triage_item_id,
        operation="triage.decline",
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
        data=TriageActionRequest(**payload),
        service_method="decline",
    )


async def snooze_triage_item(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Idempotently snooze one triage item until a future timestamp."""
    return await _mutate_triage_item(
        db,
        actor,
        triage_item_id,
        operation="triage.snooze",
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
        data=TriageSnoozeRequest(**payload),
        service_method="snooze",
    )


async def mark_triage_item_duplicate(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Idempotently mark one item as a duplicate of an item or task."""
    return await _mutate_triage_item(
        db,
        actor,
        triage_item_id,
        operation="triage.mark_duplicate",
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
        data=TriageDuplicateRequest(**payload),
        service_method="mark_duplicate",
    )


async def convert_triage_to_task(
    db: AsyncSession,
    actor: AgentActor,
    triage_item_id: int,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: idempotently convert one locked triage item to one task."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    actor_id = actor.id
    data = TriageConvertToTaskRequest(**payload)
    request_payload = _triage_audited_request(
        command,
        {
            "triage_item_id": triage_item_id,
            "conversion": data.model_dump(mode="json"),
        },
    )
    operation = "triage.convert_to_task"
    target_type = "triage_item"
    replay = await _triage_command_replay(
        db,
        actor_id=actor_id,
        operation=operation,
        target_type=target_type,
        target_id=triage_item_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay

    service = TriageService(db)
    try:
        # Serialize conversion on the source item, then recheck the receipt in
        # case an identical concurrent request committed while this call waited.
        item = await service.get_by_id(triage_item_id, for_update=True)
        if item is None:
            await db.rollback()
            return None
        replay = await _triage_command_replay(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
        )
        if replay is not None:
            await db.rollback()
            return replay

        result = await service.convert_to_task(
            triage_item_id,
            data,
            commit=False,
        )
        if result is None:  # pragma: no cover - protected by the locked read
            await db.rollback()
            return None
        item, task = result
        response = TriageConvertToTaskResponse(
            triage_item=TriageItemResponse.model_validate(item),
            task=TaskService(db).task_to_response(task),
            source_link=TriageSourceLinkOutcome.for_link(item.source_url),
        ).model_dump(mode="json")
        await _stage_triage_command_audit_event(
            db,
            actor=actor,
            operation=operation,
            triage_item_id=triage_item_id,
            command=command,
        )
        _stage_triage_command_receipt(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
            command=command,
        )
        return await _commit_triage_command(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
            response=response,
        )
    except TriageConflictError:
        await db.rollback()
        replay = await _triage_command_replay(
            db,
            actor_id=actor_id,
            operation=operation,
            target_type=target_type,
            target_id=triage_item_id,
            idempotency_key=key,
            request_payload=request_payload,
        )
        if replay is not None:
            return replay
        raise
    except Exception:
        await db.rollback()
        raise


async def list_releases_for_project(db: AsyncSession, project_id: int) -> list[dict[str, Any]] | None:
    """MCP handler: list releases for a project."""
    releases = await ReleaseService(db).list_for_project(project_id)
    return _responses(ReleaseResponse, releases) if releases is not None else None


async def get_release(db: AsyncSession, release_id: int) -> dict[str, Any] | None:
    """MCP handler: get a release."""
    release = await ReleaseService(db).get_by_id(release_id)
    return _response(ReleaseResponse, release) if release else None


async def list_release_deployments(
    db: AsyncSession,
    project_id: int,
    release_id: int,
) -> list[dict[str, Any]] | None:
    """MCP handler: list a release's recorded deployments, newest first."""
    from app.schemas.release import ReleaseDeploymentResponse
    from app.services.release_deployment_service import ReleaseDeploymentService

    deployments = await ReleaseDeploymentService(db).list_for_release(project_id, release_id)
    return _responses(ReleaseDeploymentResponse, deployments) if deployments is not None else None


async def record_release_deployment(
    db: AsyncSession,
    project_id: int,
    release_id: int,
    payload: dict[str, Any],
) -> dict[str, Any] | None:
    """MCP handler: record one deployment of a release, or return the recorded one."""
    from app.schemas.release import (
        ReleaseDeploymentCreate,
        ReleaseDeploymentRecordResult,
        ReleaseDeploymentResponse,
    )
    from app.services.release_deployment_service import (
        ReleaseDeploymentConflictError,
        ReleaseDeploymentService,
    )

    data = ReleaseDeploymentCreate.model_validate(payload)
    try:
        result = await ReleaseDeploymentService(db).record(
            project_id, release_id, data, recorded_via="mcp",
        )
    except ReleaseDeploymentConflictError as exc:
        raise AgentConflictError(str(exc)) from exc
    if result is None:
        return None
    deployment, created = result
    return ReleaseDeploymentRecordResult(
        created=created,
        deployment=ReleaseDeploymentResponse.model_validate(deployment),
    ).model_dump(mode="json")


async def find_release_by_version(db: AsyncSession, project_id: int, version: str) -> dict[str, Any]:
    """MCP handler: the one eligible release for a project and version, refused like REST otherwise."""
    return _response(ReleaseResponse, await ReleaseService(db).find_eligible_by_version(project_id, version))


async def check_release_move(
    db: AsyncSession,
    release_id: int,
    target_project_id: int,
    *,
    unlink_task_ids: list[int] | None = None,
    expected_project_id: int | None = None,
) -> dict[str, Any] | None:
    """MCP handler: report every reason a release move would be refused, without changing anything."""
    check = await ReleaseService(db).check_move(release_id, ReleaseMoveRequest(
        target_project_id=target_project_id,
        expected_project_id=expected_project_id,
        unlink_task_ids=unlink_task_ids or [],
    ))
    return _response(ReleaseMoveCheckResponse, check) if check else None


async def _release_command(
    db: AsyncSession,
    actor: AgentActor,
    release_id: int,
    *,
    operation: str,
    payload: dict[str, Any],
    mutate: Callable[[ReleaseService], Any],
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """Apply one release command once per idempotency key with an exact receipt."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request_payload = _triage_audited_request(command, {"release_id": release_id, **payload})
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    release = await mutate(ReleaseService(db))
    if release is None:
        return None
    response = _response(ReleaseResponse, release)
    _stage_triage_command_receipt(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
        command=command,
    )
    return await _commit_triage_command(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
    )


async def move_release(
    db: AsyncSession,
    actor: AgentActor,
    release_id: int,
    target_project_id: int,
    *,
    unlink_task_ids: list[int] | None = None,
    expected_project_id: int | None = None,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: move a release, with its ID and history, to another project."""
    data = ReleaseMoveRequest(
        target_project_id=target_project_id,
        expected_project_id=expected_project_id,
        unlink_task_ids=unlink_task_ids or [],
        reason=rationale,
    )
    return await _release_command(
        db, actor, release_id,
        operation="release.move",
        payload=data.model_dump(mode="json"),
        mutate=lambda service: service.move(release_id, data, commit=False),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )


async def archive_release(
    db: AsyncSession,
    actor: AgentActor,
    release_id: int,
    reason: str,
    *,
    superseded_by_release_id: int | None = None,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: archive a historical release with provenance."""
    data = ReleaseArchiveRequest(reason=reason, superseded_by_release_id=superseded_by_release_id)
    return await _release_command(
        db, actor, release_id,
        operation="release.archive",
        payload=data.model_dump(mode="json"),
        mutate=lambda service: service.archive(release_id, data, commit=False),
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )


async def list_label_groups(db: AsyncSession, include_inactive: bool = False) -> list[dict[str, Any]]:
    """MCP handler: list label groups."""
    groups = await LabelService(db).list_groups(include_inactive=include_inactive)
    return _responses(LabelGroupResponse, groups)


async def list_labels(
    db: AsyncSession,
    group_id: Optional[int] = None,
    group_key: Optional[str] = None,
    include_inactive: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: list labels."""
    service = LabelService(db)
    if group_id is not None and group_key is None:
        group = await service.get_group_by_id(group_id)
        if group is None:
            return []
        group_key = group.key
    labels = await service.list_labels(group_key=group_key, include_inactive=include_inactive)
    return _responses(LabelResponse, labels)


async def list_templates(
    db: AsyncSession,
    template_type: Optional[str] = None,
    include_inactive: bool = False,
) -> list[dict[str, Any]]:
    """MCP handler: list work templates."""
    normalized_type = TemplateType(template_type) if template_type else None
    templates = await TemplateService(db).list_templates(
        template_type=normalized_type,
        include_inactive=include_inactive,
    )
    return _responses(WorkTemplateResponse, templates)


async def list_saved_views(
    db: AsyncSession,
    view_type: Optional[str] = None,
) -> list[dict[str, Any]]:
    """MCP handler: list shared/system saved views visible without a user session."""
    service = SavedViewService(db)
    if view_type:
        views = await service.list_visible(SavedViewType(view_type), session_id=None)
    else:
        views = []
        for candidate_type in SavedViewType:
            views.extend(await service.list_visible(candidate_type, session_id=None))
    return [view.model_dump(mode="json") for view in views]


async def list_external_links(
    db: AsyncSession,
    entity_type: str,
    entity_id: int,
) -> list[dict[str, Any]]:
    """MCP handler: list external links for a supported entity."""
    service = ExternalLinkService(db)
    links = (
        await service.list_task_links(entity_id)
        if entity_type == "task"
        else await service.list_for_entity(entity_type, entity_id)
    )
    if links is None:
        return []
    return [service.link_to_response(link).model_dump(mode="json") for link in links]


async def create_task_github_link(
    db: AsyncSession,
    actor: AgentActor,
    task_id: int,
    url: str,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: idempotently link a GitHub URL to a task."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request_payload = _triage_audited_request(
        command,
        {"task_id": task_id, "url": url},
    )
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation="external_link.github.create",
        target_type="task",
        target_id=task_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    if not await lock_task_context(db, task_id):
        return None
    # The context lock may have waited for an exact concurrent command. Resolve
    # its durable receipt before evaluating provider-level duplicate state.
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation="external_link.github.create",
        target_type="task",
        target_id=task_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    service = ExternalLinkService(db)
    try:
        link = await service.create_task_github_link(task_id, url, commit=False)
    except ExternalLinkConflictError as exc:
        raise AgentConflictError(str(exc)) from exc
    if link is None:
        return None
    response = service.link_to_response(link).model_dump(mode="json")
    await _stage_context_command_audit_event(
        db,
        actor=actor,
        operation="external_link.github.create",
        target_type="task",
        target_id=task_id,
        command=command,
        task_id=task_id,
        details={"external_link_id": link.id, "url": link.url},
    )
    _stage_triage_command_receipt(
        db,
        actor_id=actor.id,
        operation="external_link.github.create",
        target_type="task",
        target_id=task_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
        command=command,
    )
    return await _commit_triage_command(
        db,
        actor_id=actor.id,
        operation="external_link.github.create",
        target_type="task",
        target_id=task_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
    )


async def create_release_github_link(
    db: AsyncSession,
    actor: AgentActor,
    release_id: int,
    url: str,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any] | None:
    """MCP handler: idempotently link a GitHub pull request, commit, or tag to a release."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    operation = "external_link.release_github.create"
    request_payload = _triage_audited_request(
        command,
        {"release_id": release_id, "url": url},
    )
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    service = ExternalLinkService(db)
    try:
        link = await service.create_release_github_link(release_id, url, commit=False)
    except ExternalLinkConflictError as exc:
        raise AgentConflictError(str(exc)) from exc
    if link is None:
        return None
    response = service.link_to_response(link).model_dump(mode="json")
    await _stage_context_command_audit_event(
        db,
        actor=actor,
        operation=operation,
        target_type="release",
        target_id=release_id,
        command=command,
        details={"external_link_id": link.id, "url": link.url},
    )
    _stage_triage_command_receipt(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
        command=command,
    )
    return await _commit_triage_command(
        db,
        actor_id=actor.id,
        operation=operation,
        target_type="release",
        target_id=release_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
    )


async def delete_external_link(
    db: AsyncSession,
    actor: AgentActor,
    link_id: int,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: idempotently delete an external link."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request_payload = _triage_audited_request(command, {"link_id": link_id})
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation="external_link.delete",
        target_type="external_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    service = ExternalLinkService(db)
    link = await service.get_by_id(link_id)
    task_id = link.entity_id if link is not None and link.entity_type == "task" else None
    deleted = await service.delete_link(link_id, commit=False)
    response = {"deleted": deleted}
    await _stage_context_command_audit_event(
        db,
        actor=actor,
        operation="external_link.delete",
        target_type="external_link",
        target_id=link_id,
        command=command,
        task_id=task_id,
        details={
            "entity_type": link.entity_type if link is not None else None,
            "entity_id": link.entity_id if link is not None else None,
        },
    )
    _stage_triage_command_receipt(
        db,
        actor_id=actor.id,
        operation="external_link.delete",
        target_type="external_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
        command=command,
    )
    return await _commit_triage_command(
        db,
        actor_id=actor.id,
        operation="external_link.delete",
        target_type="external_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
    )


async def search_request_sources(
    db: AsyncSession,
    q: Optional[str] = None,
    source_type: Optional[str] = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """MCP handler: search request sources."""
    sources = await RequestSourceService(db).search_sources(
        q=q,
        source_type=source_type,
        limit=limit,
    )
    return _responses(RequestSourceResponse, sources)


async def list_request_source_links(
    db: AsyncSession,
    target_type: str,
    target_id: int,
) -> list[dict[str, Any]]:
    """MCP handler: list request-source links for a target."""
    links = await RequestSourceService(db).list_links_for_target(target_type, target_id)
    return _responses(RequestSourceLinkWithSourceResponse, links)


async def create_request_source_link(
    db: AsyncSession,
    actor: AgentActor,
    payload: dict[str, Any],
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: idempotently create an attributed request-source link."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request = RequestSourceLinkCreateRequest(**payload)
    request_payload = _triage_audited_request(
        command,
        request.model_dump(mode="json"),
    )
    target_type = str(request.target_type.value)
    actor_id = actor.id
    for attempt in range(REQUEST_SOURCE_WRITE_MAX_ATTEMPTS):
        replay = await _triage_command_replay(
            db,
            actor_id=actor_id,
            operation="request_source.link.create",
            target_type=target_type,
            target_id=request.target_id,
            idempotency_key=key,
            request_payload=request_payload,
        )
        if replay is not None:
            return replay

        try:
            current_actor = await db.get(AgentActor, actor_id)
            if current_actor is None:
                raise AgentConflictError("Agent actor is unavailable")
            service = RequestSourceService(db)
            link = await service.create_link(request, commit=False)
            loaded = await service.get_link(link.id)
            if loaded is None:
                raise AgentConflictError("Created request-source link is unavailable")
            response = _response(RequestSourceLinkWithSourceResponse, loaded)
            await _stage_context_command_audit_event(
                db,
                actor=current_actor,
                operation="request_source.link.create",
                target_type=target_type,
                target_id=request.target_id,
                command=command,
                task_id=request.target_id if target_type == "task" else None,
                details={
                    "request_source_id": link.request_source_id,
                    "request_source_link_id": link.id,
                },
            )
            _stage_triage_command_receipt(
                db,
                actor_id=actor_id,
                operation="request_source.link.create",
                target_type=target_type,
                target_id=request.target_id,
                idempotency_key=key,
                request_payload=request_payload,
                response=response,
                command=command,
            )
            return await _commit_triage_command(
                db,
                actor_id=actor_id,
                operation="request_source.link.create",
                target_type=target_type,
                target_id=request.target_id,
                idempotency_key=key,
                request_payload=request_payload,
                response=response,
            )
        except RequestSourceConflictError:
            await db.rollback()
            replay = await _triage_command_replay(
                db,
                actor_id=actor_id,
                operation="request_source.link.create",
                target_type=target_type,
                target_id=request.target_id,
                idempotency_key=key,
                request_payload=request_payload,
            )
            if replay is not None:
                return replay
            raise
        except TaskContextVersionConflictError:
            await db.rollback()
            replay = await _triage_command_replay(
                db,
                actor_id=actor_id,
                operation="request_source.link.create",
                target_type=target_type,
                target_id=request.target_id,
                idempotency_key=key,
                request_payload=request_payload,
            )
            if replay is not None:
                return replay
            if attempt + 1 >= REQUEST_SOURCE_WRITE_MAX_ATTEMPTS:
                raise
            await asyncio.sleep(min(0.01 * (2**attempt), 0.2))
        except OperationalError as exc:
            await db.rollback()
            message = str(exc).lower()
            sqlite_write_race = any(
                marker in message
                for marker in (
                    "database is locked",
                    "database table is locked",
                    "database schema is locked",
                )
            )
            if not sqlite_write_race or attempt + 1 >= REQUEST_SOURCE_WRITE_MAX_ATTEMPTS:
                raise
            await asyncio.sleep(min(0.01 * (2**attempt), 0.2))

    raise AgentConflictError("Request-source link command could not be serialized")


async def unlink_request_source(
    db: AsyncSession,
    actor: AgentActor,
    link_id: int,
    *,
    idempotency_key: str,
    rationale: str,
    correlation_id: str,
) -> dict[str, Any]:
    """MCP handler: idempotently unlink a request source."""
    command = _triage_command_context(
        idempotency_key=idempotency_key,
        rationale=rationale,
        correlation_id=correlation_id,
    )
    key = command.idempotency_key
    request_payload = _triage_audited_request(command, {"link_id": link_id})
    replay = await _triage_command_replay(
        db,
        actor_id=actor.id,
        operation="request_source.link.delete",
        target_type="request_source_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
    )
    if replay is not None:
        return replay
    service = RequestSourceService(db)
    link = await service.get_link(link_id)
    task_id = link.task_id if link is not None else None
    deleted = await service.unlink(link_id, commit=False)
    response = {"deleted": deleted}
    await _stage_context_command_audit_event(
        db,
        actor=actor,
        operation="request_source.link.delete",
        target_type="request_source_link",
        target_id=link_id,
        command=command,
        task_id=task_id,
        details={
            "request_source_id": link.request_source_id if link is not None else None,
            "target_type": (
                "task"
                if link is not None and link.task_id is not None
                else "project"
                if link is not None and link.project_id is not None
                else "triage_item"
                if link is not None and link.triage_item_id is not None
                else None
            ),
        },
    )
    _stage_triage_command_receipt(
        db,
        actor_id=actor.id,
        operation="request_source.link.delete",
        target_type="request_source_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
        command=command,
    )
    return await _commit_triage_command(
        db,
        actor_id=actor.id,
        operation="request_source.link.delete",
        target_type="request_source_link",
        target_id=link_id,
        idempotency_key=key,
        request_payload=request_payload,
        response=response,
    )


async def recommend_assignees_for_task(db: AsyncSession, task_id: int) -> list[dict[str, Any]] | None:
    """MCP handler: recommend assignees for a task."""
    recommendations = await AssigneeRecommendationService(db).recommend_for_task(task_id)
    return _dump(recommendations) if recommendations is not None else None


async def recommend_assignees_for_triage(
    db: AsyncSession,
    triage_item_id: int,
    iteration_id: Optional[int] = None,
) -> list[dict[str, Any]] | None:
    """MCP handler: recommend assignees for triage intake."""
    recommendations = await AssigneeRecommendationService(db).recommend_for_triage(
        triage_item_id,
        iteration_id=iteration_id,
    )
    return _dump(recommendations) if recommendations is not None else None


async def system_runtime_config_status(db: AsyncSession) -> dict[str, Any]:
    """MCP handler: return redacted runtime config status."""
    response = await RuntimeSettingsService(db).system_response()
    return SystemSettingsResponse.model_validate(response).model_dump(mode="json")


def _admin_read_payload(value: Any) -> Any:
    """The JSON a REST admin read sends, after the same redaction its middleware applies."""
    from fastapi.encoders import jsonable_encoder
    from app.admin_read import redact_admin_read
    return redact_admin_read(jsonable_encoder(value))


async def admin_read_settings(db, reader: AgentActor) -> dict[str, Any]:
    """MCP handler: the runtime settings as GET /system-settings returns them to an admin reader."""
    from app.settings_read import redact_system_settings, withholds
    response = await RuntimeSettingsService(db).system_response()
    if withholds(db.info.get("authority")):
        response = redact_system_settings(response)
    return _admin_read_payload(SystemSettingsResponse.model_validate(response))


async def admin_read_team_setup_status(db, reader: AgentActor, topology_key: str | None = None) -> dict[str, Any]:
    """MCP handler: team setup status as GET /agent/team-setup/status returns it to an admin reader."""
    return _admin_read_payload(await AgentTeamSetupService(db).status(reader, topology_key=topology_key))


async def admin_read_model_catalog(db, reader: AgentActor, include_disabled: bool = False) -> dict[str, Any]:
    """MCP handler: the model catalog with actor bindings, as the two model GET routes return them to an admin reader."""
    service = AgentModelCatalogService(db)
    return {
        "catalog": _admin_read_payload(await service.list_catalog(reader, include_disabled=include_disabled)),
        "bindings": _admin_read_payload(await service.list_bindings(reader, include_disabled=include_disabled)),
    }


async def get_task_actions(db, actor, task_id):
    """Return the shared principal-specific command availability."""
    from app.services.task_domain_service import TaskDomainService
    return (await TaskDomainService(db).allowed_actions(task_id, root_blocker=True)).model_dump(mode="json")


async def get_task_detail(db, actor, task_id, limit=50):
    """Return bounded UI context, explicitly separate from execution context."""
    from app.services.task_detail_service import TaskDetailService
    detail = await TaskDetailService(db).detail(task_id, limit=limit)
    return detail.model_dump(mode="json") if detail else None


async def get_task_progress_history(db, actor, task_id, limit=10, after_id=0):
    """Read the same bounded, oldest-first progress history as REST."""
    from fastapi.encoders import jsonable_encoder
    from fastapi import HTTPException
    from app.models.task_brief import TaskProgressRecord
    from app.routers.task_domain import brief_history_page
    if not 1 <= limit <= 20 or after_id < 0:
        raise ValueError("limit must be 1..20 and after_id must be nonnegative")
    try:
        return jsonable_encoder(await brief_history_page(db, task_id, TaskProgressRecord, after_id, limit))
    except HTTPException as exc:
        if exc.status_code == 404:
            raise LookupError(exc.detail) from exc
        raise


async def apply_task_command(db, actor, task_id, payload):
    """Apply the same guarded domain command exposed over REST."""
    from app.schemas.task_domain import TaskActionRequest
    from app.services.task_domain_service import TaskDomainService
    task = await TaskDomainService(db).command(task_id, TaskActionRequest.model_validate(payload))
    return TaskService(db).task_to_response(task).model_dump(mode="json")


async def create_project_backlog_task(db, actor, project_id, payload):
    """Capture durable project work without scheduling or capacity fabrication."""
    from app.schemas.task import TaskCreate
    data = TaskCreate.model_validate(payload)
    if data.project_id is not None and data.project_id != project_id:
        raise ValueError("Task project must match the backlog destination")
    task = await TaskService(db).create(None, data.model_copy(update={"project_id": project_id}))
    return TaskService(db).task_to_response(task).model_dump(mode="json")


async def write_task_brief(db, actor, task_id, payload):
    """Write canonical fields using the shared task context version."""
    from app.schemas.task_brief import BriefWrite
    from app.services.task_brief_service import TaskBriefService
    task = await TaskBriefService(db).write(task_id, BriefWrite.model_validate(payload))
    return TaskService(db).task_to_response(task).model_dump(mode="json")


async def check_task_routing(db, actor, task_id, assignee_id=None, routing=None):
    """Check a brief's routing, or a proposed one, against the current or a proposed assignee. Nothing is written."""
    from app.schemas.task_routing import TaskRouting
    from app.services.task_brief_service import TaskBriefService
    proposed = TaskRouting.model_validate(routing) if routing is not None else None
    return (await TaskBriefService(db).routing_check(task_id, assignee_id, routing=proposed)).model_dump(mode="json")


async def convert_task_routing(db, actor, task_id, payload):
    """Preview or apply moving a brief's free-text routing into structured routing."""
    from app.schemas.task_routing import RoutingConvert
    from app.services.task_brief_service import TaskBriefService
    result = await TaskBriefService(db).routing_conversion(task_id, RoutingConvert.model_validate(payload))
    return result.model_dump(mode="json")


async def convert_triage_to_backlog(db, actor, triage_item_id, payload):
    """Use an explicit project backlog destination while preserving legacy conversion."""
    from app.schemas.triage import TriageConvertToBacklogRequest
    result = await TriageService(db).convert_to_task(triage_item_id, TriageConvertToBacklogRequest.model_validate(payload))
    if result is None:
        return None
    item, task = result
    return TriageConvertToTaskResponse(
        triage_item=TriageItemResponse.model_validate(item),
        task=TaskService(db).task_to_response(task),
        source_link=TriageSourceLinkOutcome.for_link(item.source_url),
    ).model_dump(mode="json")
