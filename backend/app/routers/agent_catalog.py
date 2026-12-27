"""Agent capability, profile, and operator-owned model catalog API."""

from decimal import Decimal
from typing import Annotated, Any, NoReturn, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.utils.agent_rationale import OptionalEncodedAgentRationale
from app.utils.not_found import is_plain_lookup_error
from app.models.agent import AgentActor
from app.authority import CATALOG_WRITE_SCOPE, AuthorityError
from app.routers.agent import (
    _admin_header_actor,
    get_agent_actor,
    get_agent_service,
    refuse_person_without_role,
    require_agent_scopes,
    workspace_admin_actor,
)
from app.routers.agent_planning import (
    _handle_agent_error,
    get_agent_planning_command_context,
)
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.review_evidence import ReviewEvidenceCommand
from app.schemas.agent_team_setup import AgentTeamRuntimeAcknowledgement
from app.schemas.agent_routing import (
    AgentModelBindingCreate,
    AgentModelBindingDisable,
    AgentModelBindingResponse,
    AgentModelBindingUpdate,
    AgentModelCatalogCreate,
    AgentModelCatalogDisable,
    AgentModelCatalogResponse,
    AgentModelCatalogUpdate,
    AgentModelMutationReceipt,
)
from app.schemas.routing_calibration import (
    RoutingCalibrationContractApprove,
    RoutingCalibrationContractDetail,
    RoutingCalibrationContractListResponse,
    RoutingCalibrationContractRevise,
    RoutingCalibrationContractSubmit,
)
from app.schemas.routing_qualification import (
    RoutingQualificationKeyDeclare,
    RoutingQualificationKeyDetail,
    RoutingQualificationKeyRegistryResponse,
    RoutingQualificationKeyRetire,
    RoutingQualificationKeyRevise,
)
from app.schemas.model_card import (
    ModelCardCreate,
    ModelCardImportReport,
    ModelCardImportRequest,
    ModelCardResponse,
    ModelCardRetire,
    ModelCardUpdate,
)
from app.schemas.team import TeamMemberProfileResponse
from app.services.agent_model_catalog_service import (
    AgentModelCatalogService,
    AgentModelConflictError,
)
from app.services.agent_planning_service import AgentPlanningService
from app.services.model_card_service import ModelCardRefusedError, ModelCardService
from app.services.agent_profile_catalog_service import AgentProfileCatalogService
from app.services.routing_calibration_contract_service import RoutingCalibrationContractService
from app.services.routing_qualification_key_service import RoutingQualificationKeyService
from app.security import ADMIN_API_KEY_HEADER, admin_api_key_is_valid
from app.services.agent_service import AgentService, actor_has_scope


router = APIRouter()


async def get_agent_model_catalog_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentModelCatalogService:
    """Return the request-scoped model control service."""

    return AgentModelCatalogService(db)


async def get_model_catalog_principal(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    admin_api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None,
) -> AgentActor:
    """Use the catalog with an agent key, or as a workspace admin.

    An agent key is authenticated exactly as on every other agent route. Without
    one, a workspace admin (a signed-in person or the admin key) acts as the
    operator, as for team setup, so an operator can declare models and connect
    the first agent before any agent key exists. An agent's admin:read request
    reads as its transient admin reader.
    """

    authority = service.db.info.get("authority")
    if not agent_api_key or authority is not None and authority.admin_read:
        actor = await workspace_admin_actor(service.db, authority)
        if actor is not None:
            return actor
        if admin_api_key_is_valid(admin_api_key):
            return _admin_header_actor()
    if not agent_api_key:
        # A signed-in person or the trusted-local browser holds a valid session: 403, not 401.
        refuse_person_without_role(authority, "The model catalog needs the owner or operator workspace role.",
                                   variant="ask_for_workspace_admin")
    return await get_agent_actor(service, agent_api_key)


def _refuse_operator_attestation(_exc: Exception) -> NoReturn:
    """An agent without admin is no operator: refuse it with the code the operator check gives."""
    raise AuthorityError("operator_required", "Workspace operator permission is required.")


OPERATOR_ATTESTATION = Depends(require_agent_scopes("admin", on_refusal=_refuse_operator_attestation))


@router.post(
    "/agent/tasks/{task_id}/review-evidence",
    dependencies=[OPERATOR_ATTESTATION],
)
async def attest_review_evidence(
    task_id: int,
    data: ReviewEvidenceCommand,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)],
):
    """Issue or revoke candidate-bound review evidence as the authenticated operator."""
    from app.services.review_evidence import record_review_evidence
    try:
        return await record_review_evidence(db,actor,task_id,data,idempotency_key=command.idempotency_key,
            rationale=command.rationale,correlation_id=command.correlation_id)
    except Exception as exc:
        _handle_agent_error(exc)


@router.post(
    "/agent/model-catalog/execution-provenance/{run_id}/reconcile",
    dependencies=[OPERATOR_ATTESTATION],
)
async def reconcile_run_provenance(
    run_id: int,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    apply: bool = False,
    expected_evidence_digest: Annotated[str | None, Query(pattern="^[a-f0-9]{64}$")] = None,
    archived_acknowledgement: AgentTeamRuntimeAcknowledgement | None = None,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    rationale: Annotated[str | None, Header(alias="X-Agent-Rationale")] = None,
    correlation_id: Annotated[str | None, Header(alias="X-Correlation-ID")] = None,
    encoded_rationale: OptionalEncodedAgentRationale = None,
):
    """Preview historical evidence or atomically apply that preview as a workspace operator."""
    from app.services.execution_reconciliation import reconcile_execution_request
    try:
        return await reconcile_execution_request(db, actor, run_id, apply=apply,
            expected_evidence_digest=expected_evidence_digest, archived_acknowledgement=archived_acknowledgement,
            idempotency_key=idempotency_key, rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (AgentModelConflictError, LookupError) as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/tasks/{task_id}/reconcile-planning-window",
    dependencies=[OPERATOR_ATTESTATION],
)
async def reconcile_task_planning_window(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    planning_receipt_id: Annotated[int | None, Query(gt=0)] = None,
    planning_actor_id: Annotated[int | None, Query(gt=0)] = None,
    planning_command_key: Annotated[str | None, Query(min_length=1,max_length=255)] = None,
    apply: bool = False, expected_evidence_digest: Annotated[str | None, Query(pattern="^[a-f0-9]{64}$")] = None,
    idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    rationale: Annotated[str | None, Header(alias="X-Agent-Rationale")] = None,
    correlation_id: Annotated[str | None, Header(alias="X-Correlation-ID")] = None,
    encoded_rationale: OptionalEncodedAgentRationale = None,
):
    """Inspect or reconcile one task after an independently proved planning cutoff extension."""
    from app.services.planning_window_reconciliation import reconcile_window
    try:
        return await reconcile_window(db, actor, task_id, planning_receipt_id, apply=apply,
            planning_actor_id=planning_actor_id,planning_command_key=planning_command_key,
            expected_evidence_digest=expected_evidence_digest, idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale, correlation_id=correlation_id)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (AgentModelConflictError, LookupError) as exc:
        _handle_model_error(exc)


def _handle_model_error(exc: Exception) -> NoReturn:
    """Map stable model-control errors without losing conflict context."""

    if isinstance(exc, AgentModelConflictError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.detail(),
        )
    if is_plain_lookup_error(exc):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "code": "agent_model_not_found",
                "message": str(exc),
            },
        )
    _handle_agent_error(exc)


def _require_catalog_read(actor: AgentActor) -> None:
    if not any(
        actor_has_scope(actor, scope)
        for scope in ("planning:read", "team:read", "tasks:read")
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Missing catalog read scope",
        )


@router.get("/agent/profile-skill-catalog", response_model=list[dict[str, Any]])
async def get_profile_skill_catalog(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Return code-owned advisory capability definitions."""
    _require_catalog_read(actor)
    return AgentProfileCatalogService(db).catalog()


@router.get("/agent/profile-presets", response_model=list[dict[str, Any]])
async def get_agent_profile_presets(
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Return reusable human-reviewable agent profile presets."""
    _require_catalog_read(actor)
    return AgentProfileCatalogService(db).presets()


@router.get("/agent/routes", response_model=list[dict[str, Any]])
async def get_agent_route_index(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Return the explainable, non-authorizing agent route index."""
    _require_catalog_read(actor)
    return AgentProfileCatalogService(db).routes()


@router.post(
    "/agent/profile-presets/{preset_key}/apply",
    response_model=TeamMemberProfileResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("team:write"))],
)
async def apply_agent_profile_preset(
    preset_key: str,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Materialize a preset through an actor-attributed exact command receipt."""
    try:
        receipt = await AgentPlanningService(db).apply_profile_preset(
            preset_key,
            actor,
            command=command,
        )
        return TeamMemberProfileResponse.model_validate(receipt.result)
    except Exception as exc:
        _handle_agent_error(exc)


@router.get(
    "/agent/model-catalog",
    response_model=list[AgentModelCatalogResponse],
)
async def list_agent_model_catalog(
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    include_disabled: Annotated[bool, Query()] = False,
):
    """Return bounded secret-free provider-neutral model declarations."""

    try:
        return await service.list_catalog(
            actor,
            include_disabled=include_disabled,
        )
    except Exception as exc:
        _handle_model_error(exc)


@router.get(
    "/agent/model-catalog/{catalog_key}",
    response_model=AgentModelCatalogResponse,
)
async def get_agent_model_catalog_entry(
    catalog_key: str,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
):
    """Return one catalog declaration by its stable WorkChord key."""

    try:
        return await service.get_catalog(actor, catalog_key.strip().lower())
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/model-catalog",
    response_model=AgentModelMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def create_agent_model_catalog_entry(
    data: AgentModelCatalogCreate,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Create a model declaration as an admin actor or the operator."""

    try:
        return await service.create_catalog(actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.patch(
    "/agent/model-catalog/{catalog_id}",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def update_agent_model_catalog_entry(
    catalog_id: int,
    data: AgentModelCatalogUpdate,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Optimistically update a model declaration."""

    try:
        return await service.update_catalog(
            catalog_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/model-catalog/{catalog_id}/disable",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def disable_agent_model_catalog_entry(
    catalog_id: int,
    data: AgentModelCatalogDisable,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Soft-disable a declaration after explicit live-work reconciliation."""

    try:
        return await service.disable_catalog(
            catalog_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_model_error(exc)


@router.get(
    "/agent/model-bindings",
    response_model=list[AgentModelBindingResponse],
)
async def list_agent_model_bindings(
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    actor_id: Annotated[int | None, Query(ge=1)] = None,
    include_disabled: Annotated[bool, Query()] = False,
):
    """Return actor binding evidence without credentials or runtime logs."""

    try:
        return await service.list_bindings(
            actor,
            actor_id=actor_id,
            include_disabled=include_disabled,
        )
    except Exception as exc:
        _handle_model_error(exc)


@router.get(
    "/agent/model-bindings/{binding_id}",
    response_model=AgentModelBindingResponse,
)
async def get_agent_model_binding(
    binding_id: int,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
):
    """Return one binding, including disabled historical evidence."""

    try:
        return await service.get_binding(actor, binding_id)
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/model-bindings",
    response_model=AgentModelMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def create_agent_model_binding(
    data: AgentModelBindingCreate,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Bind an existing actor to one existing catalog entry."""

    try:
        return await service.create_binding(actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.patch(
    "/agent/model-bindings/{binding_id}",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def update_agent_model_binding(
    binding_id: int,
    data: AgentModelBindingUpdate,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Optimistically update one actor model binding."""

    try:
        return await service.update_binding(
            binding_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/model-bindings/{binding_id}/disable",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def disable_agent_model_binding(
    binding_id: int,
    data: AgentModelBindingDisable,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        AgentModelCatalogService,
        Depends(get_agent_model_catalog_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Soft-disable a binding without deleting assignment or run evidence."""

    try:
        return await service.disable_binding(
            binding_id,
            actor,
            data,
            command=command,
        )
    except Exception as exc:
        _handle_model_error(exc)


async def get_routing_qualification_key_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> RoutingQualificationKeyService:
    """Return the request-scoped qualification key registry."""

    return RoutingQualificationKeyService(db)


@router.get(
    "/agent/routing-qualification-keys",
    response_model=RoutingQualificationKeyRegistryResponse,
)
async def list_routing_qualification_keys(
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingQualificationKeyService,
        Depends(get_routing_qualification_key_service),
    ],
    include_retired: Annotated[bool, Query()] = False,
):
    """Return the built-in routing keys and the deployment's declared keys."""

    try:
        return await service.list_registry(actor, include_retired=include_retired)
    except Exception as exc:
        _handle_model_error(exc)


@router.get(
    "/agent/routing-qualification-keys/{key}",
    response_model=RoutingQualificationKeyDetail,
)
async def get_routing_qualification_key(
    key: str,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingQualificationKeyService,
        Depends(get_routing_qualification_key_service),
    ],
):
    """Return one declared key with its revisions and the entries and tasks naming it."""

    try:
        return await service.get_key(actor, key)
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/routing-qualification-keys",
    response_model=AgentModelMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def declare_routing_qualification_key(
    data: RoutingQualificationKeyDeclare,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingQualificationKeyService,
        Depends(get_routing_qualification_key_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Declare a qualification key, or declare a retired one again, as the operator."""

    try:
        return await service.declare(actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.patch(
    "/agent/routing-qualification-keys/{key}",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def revise_routing_qualification_key(
    key: str,
    data: RoutingQualificationKeyRevise,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingQualificationKeyService,
        Depends(get_routing_qualification_key_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Optimistically revise an active key's label or description."""

    try:
        return await service.revise(key, actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/routing-qualification-keys/{key}/retire",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def retire_routing_qualification_key(
    key: str,
    data: RoutingQualificationKeyRetire,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingQualificationKeyService,
        Depends(get_routing_qualification_key_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Retire a key; refused while a catalog entry or open task requirement names it."""

    try:
        return await service.retire(key, actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


async def get_routing_calibration_contract_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> RoutingCalibrationContractService:
    """Return the request-scoped calibration contract service."""

    return RoutingCalibrationContractService(db)


@router.get(
    "/agent/routing-calibration-contracts",
    response_model=RoutingCalibrationContractListResponse,
)
async def list_routing_calibration_contracts(
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingCalibrationContractService,
        Depends(get_routing_calibration_contract_service),
    ],
):
    """Return every calibration contract and whether any is approved."""

    try:
        return await service.list_contracts(actor)
    except Exception as exc:
        _handle_model_error(exc)


@router.get(
    "/agent/routing-calibration-contracts/{key}",
    response_model=RoutingCalibrationContractDetail,
)
async def get_routing_calibration_contract(
    key: str,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingCalibrationContractService,
        Depends(get_routing_calibration_contract_service),
    ],
):
    """Return one calibration contract with every revision it has had."""

    try:
        return await service.get_contract(actor, key)
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/routing-calibration-contracts",
    response_model=AgentModelMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def submit_routing_calibration_contract(
    data: RoutingCalibrationContractSubmit,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingCalibrationContractService,
        Depends(get_routing_calibration_contract_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Submit a new calibration contract as the operator; it starts unapproved."""

    try:
        return await service.submit(actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.put(
    "/agent/routing-calibration-contracts/{key}",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def revise_routing_calibration_contract(
    key: str,
    data: RoutingCalibrationContractRevise,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingCalibrationContractService,
        Depends(get_routing_calibration_contract_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Submit complete new terms as the next revision; an earlier approval lapses."""

    try:
        return await service.revise(key, actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


@router.post(
    "/agent/routing-calibration-contracts/{key}/approve",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def approve_routing_calibration_contract(
    key: str,
    data: RoutingCalibrationContractApprove,
    actor: Annotated[AgentActor, Depends(get_model_catalog_principal)],
    service: Annotated[
        RoutingCalibrationContractService,
        Depends(get_routing_calibration_contract_service),
    ],
    command: Annotated[
        AgentPlanningCommandContext,
        Depends(get_agent_planning_command_context),
    ],
):
    """Approve the submitted terms by revision and digest, as a principal other than the submitter."""

    try:
        return await service.approve(key, actor, data, command=command)
    except Exception as exc:
        _handle_model_error(exc)


async def get_model_card_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> ModelCardService:
    """Return the request-scoped model card service."""

    return ModelCardService(db)


def _handle_card_error(exc: Exception) -> NoReturn:
    """Name the offending field for a refused link, as request validation does."""

    if isinstance(exc, ModelCardRefusedError):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=exc.detail(),
        )
    _handle_model_error(exc)


CardService = Annotated[ModelCardService, Depends(get_model_card_service)]
CardActor = Annotated[AgentActor, Depends(get_model_catalog_principal)]
CardCommand = Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]


@router.get("/agent/model-cards", response_model=list[ModelCardResponse])
async def list_model_cards(
    actor: CardActor,
    service: CardService,
    provider: Annotated[str | None, Query(max_length=120)] = None,
    domain: Annotated[str | None, Query(max_length=80)] = None,
    modality: Annotated[str | None, Query(max_length=120)] = None,
    max_input_price: Annotated[Decimal | None, Query(ge=0, max_digits=24, decimal_places=12)] = None,
    max_output_price: Annotated[Decimal | None, Query(ge=0, max_digits=24, decimal_places=12)] = None,
    catalog_key: Annotated[str | None, Query(max_length=120)] = None,
    include_retired: Annotated[bool, Query()] = False,
):
    """List model cards; every filter given must match. Retired cards only on request."""

    try:
        return await service.list_cards(
            actor,
            provider=provider,
            domain=domain,
            modality=modality,
            max_input_price=max_input_price,
            max_output_price=max_output_price,
            catalog_key=catalog_key,
            include_retired=include_retired,
        )
    except Exception as exc:
        _handle_card_error(exc)


@router.post(
    "/agent/model-cards/import",
    response_model=ModelCardImportReport,
    dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))],
)
async def import_model_cards(
    data: ModelCardImportRequest,
    actor: CardActor,
    service: CardService,
    command: CardCommand,
):
    """Create or replace cards from a batch; a dry run reports the outcome and writes nothing."""

    try:
        return await service.import_cards(actor, data, command=command)
    except Exception as exc:
        _handle_card_error(exc)


@router.get("/agent/model-cards/{card_key}", response_model=ModelCardResponse)
async def get_model_card(card_key: str, actor: CardActor, service: CardService):
    """Return one card by key, retired or not."""

    try:
        return await service.get_card(actor, card_key.strip().lower())
    except Exception as exc:
        _handle_card_error(exc)


@router.post(
    "/agent/model-cards",
    response_model=AgentModelMutationReceipt,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))],
)
async def create_model_card(
    data: ModelCardCreate,
    actor: CardActor,
    service: CardService,
    command: CardCommand,
):
    """Add a card at revision 1; a key already in use is refused with 409."""

    try:
        return await service.create(actor, data, command=command)
    except Exception as exc:
        _handle_card_error(exc)


@router.patch(
    "/agent/model-cards/{card_key}",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))],
)
async def update_model_card(
    card_key: str,
    data: ModelCardUpdate,
    actor: CardActor,
    service: CardService,
    command: CardCommand,
):
    """Replace the named fields of a card at its expected revision."""

    try:
        return await service.update(card_key, actor, data, command=command)
    except Exception as exc:
        _handle_card_error(exc)


@router.post(
    "/agent/model-cards/{card_key}/retire",
    response_model=AgentModelMutationReceipt,
    dependencies=[Depends(require_agent_scopes(CATALOG_WRITE_SCOPE))],
)
async def retire_model_card(
    card_key: str,
    data: ModelCardRetire,
    actor: CardActor,
    service: CardService,
    command: CardCommand,
):
    """Retire a card; it stays readable and marked retired."""

    try:
        return await service.retire(card_key, actor, data, command=command)
    except Exception as exc:
        _handle_card_error(exc)
