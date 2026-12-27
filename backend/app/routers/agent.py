"""Agent integration API router."""
import json
import logging
from collections.abc import Callable
from typing import Annotated, Any, NoReturn, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, Response, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.utils.agent_rationale import EncodedAgentRationale
from app.utils.not_found import NotFoundError, is_plain_lookup_error
from app.refusal_next_steps import ReviewRefused
from app.agent_contract import agent_contract_features
from app.config import get_settings
from app.database import get_db
from app.models.agent import AgentActor
from app.models.team_member import TeamMemberProfile
from app.project_access import project_access_notice, with_access_notice
from app.admin_read import ADMIN_READ_SCOPE, ADMIN_READ_SERVICE_SCOPES
from app.authority import AGENT_TASK_WRITE_SCOPES, AuthorityError, refuse_person_without_agent_key
from app.http_authority import is_workspace_admin, require_workspace_admin_authority
from app.refusal_next_steps import next_step_for
from app.security import ADMIN_API_KEY_HEADER, admin_api_key_is_valid
from app.schemas.agent import (
    AgentAssignmentPage,
    AgentActorCreate,
    AgentActorCreatedResponse,
    AgentActorDrain,
    AgentActorDrainResponse,
    AgentActorRosterItem,
    AgentActorResponse,
    AgentActorUpdate,
    AgentDiscoveryTriageCreate,
    AgentDiscoveryTriageResponse,
    AgentCapabilitiesResponse,
    AgentHarnessSession,
    AgentReviewHarnessSessionResponse,
    AgentRunHarnessSessionResponse,
    AgentReviewVerdict,
    AgentReviewVerdictResponse,
    AgentMergeApprovalReceipt,
    AgentMergeClose,
    AgentMergeCloseResponse,
    AgentReviewQueueResponse,
    AgentRecoveryListResponse,
    AgentRetainedEstimate,
    AgentRetainedEstimateReceipt,
    AgentRecoveryRelease,
    AgentRecoveryReleaseResponse,
    AgentRecoveryRequeue,
    AgentRecoveryRequeueResponse,
    AgentRunCreate,
    AgentRunEventCreate,
    AgentRunEventResponse,
    AgentRunFinish,
    AgentRunResponse,
    AgentTaskAssignmentCreate,
    AgentAssignmentReadItem,
    AgentTaskAssignmentResponse,
    AgentTaskAssignmentUpdate,
    AgentTaskContextResponse,
    AgentTaskCreate,
    AgentTaskPatch,
    AgentWorkBegin,
    AgentWorkBeginResponse,
    AgentWorkDecisionResponse,
    AgentWorkRenew,
    AgentWorkSubmit,
    AgentRetainedOutputAttestation,
    AgentWorkTerminal,
    AgentWorkTerminalResponse,
    ModelAwareAgentTaskAssignmentCreate,
    ModelAwareAgentTaskAssignmentUpdate,
    ModelAwareAgentWorkBegin,
    TaskClaimRequest,
    TaskClaimResponse,
    TaskEventCreate,
    TaskEventResponse,
    AgentPipelineResponse,
    AgentPipelinePage,
    AgentPipelinePageQuery,
    AgentProjectUpdateCreate,
    AgentProjectUpdateResponse,
    AgentRunDetailResponse,
)
from app.schemas.common import MessageResponse
from app.schemas.maintenance import MaintenanceOwnerAcknowledgement
from app.schemas.pm import (
    InstallationId,
    PMHarnessActivation,
    PMHarnessAttach,
    PMHarnessEnrollment,
    PMHarnessHandoff,
    PMHarnessRead,
    PMHarnessStatus,
    PMHarnessWriter,
    PMPrimaryTransfer,
    PMProjectOwnerRead,
    PMProjectOwnerUpdate,
)
from app.schemas.agent_skill_bundle import SkillBundleCatalogResponse
from app.schemas.agent_routing import (
    AgentRoutingPreviewCreate,
    ReviewerFeasibility,
    ReviewerFeasibilityRequest,
    AgentRoutingPreviewResponse,
)
from app.schemas.agent_team_setup import (
    AgentTeamDirectoryEntry,
    AgentTeamDirectoryTeam,
    AgentTeamRename,
    AgentTeamStartingPoints,
    AgentTeamWaitingRemovalPreview,
    STABLE_KEY_PATTERN,
    AgentTeamApplyRequest,
    AgentTeamApplyResponse,
    AgentTeamConnectApplyRequest,
    AgentTeamConnectPlanRequest,
    AgentTeamManifestRequest,
    AgentTeamPlanRequest,
    AgentTeamReconciliationPlan,
    AgentTeamRemovalConfirmation,
    AgentTeamRemovalPreview,
    AgentTeamRuntimeAcknowledgement,
    AgentTeamRuntimeAcknowledgementResponse,
    AgentTeamRuntimeIdentityChangeAcknowledgement,
    AgentTeamRuntimeIdentityChangeReceipt,
    AgentTeamSetupReport,
    AgentTeamSetupTarget,
    AgentTeamStatusResponse,
    AgentTeamTopologyResponse,
    AgentTeamValidateResponse,
    ManifestRuleError,
    validation_error_item,
)
from app.schemas.agent_planning import AgentPlanningCommandContext
from app.schemas.task import TaskResponse
from app.utils.public_origin import external_server_url
from app.utils.time import utc_now
from app.services.agent_service import (
    ADMIN_KEY_PRINCIPAL_NAME,
    person_operator_name,
    AgentConflictError,
    AgentPermissionError,
    AgentService,
    actor_has_scope,
    actor_scopes,
    require_scope,
)
from app.services.agent_work_service import AgentWorkService
from app.services.agent_routing_service import (
    _ROUTING_READ_SCOPES,
    AgentRoutingConflictError,
    AgentRoutingService,
)
from app.services.agent_routing_rollout import (
    AgentRoutingRolloutService,
    AgentRoutingTopologyReadinessStatus,
)
from app.services.agent_skill_bundle_service import (
    AgentSkillBundleService,
    SkillBundleArtifactError,
)
from app.services.agent_team_setup_service import (
    WORKSPACE_ROLE_REQUIRED,
    AgentTeamSetupConflictError,
    AgentTeamSetupPermissionError,
    AgentTeamSetupService,
)
from app.routers.agent_skill_bundles import get_agent_skill_bundle_service
from app.services.task_service import TaskVersionConflictError
from app.schemas.execution_usage import ExecutionUsageResponse, ExecutionUsageWrite
from app.services.execution_usage_service import EXECUTION_USAGE_WRITE_SCOPES, ExecutionUsageService
from app.schemas.runtime_observation import (
    AgentRuntimeObservationCleanupResponse,
    AgentRuntimeObservationCreate,
    AgentRuntimeObservationResponse,
)
from app.services.runtime_observation_service import RuntimeObservationService
from app.schemas.agent_run_read import AgentRunReadItem
from app.services.agent_run_read_service import AgentRunReadService, run_harness_sessions

from app.services.accepted_prerequisites import with_acceptance_state
from app.services.pm_harness_service import PMHarnessService
from app.services.pm_ownership_service import PMOwnershipService

router = APIRouter()
logger = logging.getLogger(__name__)


def _if_none_match_matches(value: Optional[str], etag: str) -> bool:
    """Apply weak If-None-Match comparison for a GET representation."""
    if not value:
        return False

    def normalize(tag: str) -> str:
        candidate = tag.strip()
        return candidate[2:] if candidate.startswith("W/") else candidate

    expected = normalize(etag)
    return any(
        candidate.strip() == "*" or normalize(candidate) == expected
        for candidate in value.split(",")
    )


async def get_agent_service(db: Annotated[AsyncSession, Depends(get_db, scope="function")]) -> AgentService:
    """Dependency for agent service."""
    return AgentService(db)


async def get_agent_work_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentWorkService:
    """Dependency for durable assignment and worker lifecycle operations."""
    return AgentWorkService(db)


async def get_agent_routing_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentRoutingService:
    """Dependency for deterministic model-aware routing operations."""
    return AgentRoutingService(db)


async def get_agent_team_setup_service(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentTeamSetupService:
    """Dependency for manifest-driven agent-team setup operations."""
    return AgentTeamSetupService(db)


async def get_agent_actor(
    service: Annotated[AgentService, Depends(get_agent_service)],
    api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
) -> AgentActor:
    """Authenticate an agent API key."""
    api_key = api_key or service.db.info.get("agent_request_key")
    if not api_key:
        refuse_person_without_agent_key(service.db.info.get("authority"))
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Agent-API-Key header",
        )
    actor = await service.authenticate(api_key)
    if not actor:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or disabled agent API key",
        )
    return actor


def require_agent_scopes(
    *scopes: str,
    on_refusal: Callable[[AgentPermissionError], NoReturn] | None = None,
) -> Callable[[Request], Any]:
    """A route dependency that refuses an agent credential holding none of ``scopes``.

    FastAPI runs route dependencies before it validates the request body, the
    path and the headers, so an agent that may not use the route gets 403 even
    when its request is empty or invalid. ``admin`` satisfies every scope, as in
    the services. Only an agent authority is checked: a signed-in person, the
    trusted-local browser, the admin key and the bootstrap key pass unchanged
    and their own checks still decide. The service keeps its scope check; this
    makes the same decision earlier. ``on_refusal`` maps the refusal the way the
    route maps the service's own (``_handle_agent_error`` by default).
    """
    required = frozenset(scopes)
    if not required:
        raise ValueError("Name at least one scope")
    names = sorted(required)
    message = (
        f"Missing required scope: {names[0]}"
        if len(names) == 1
        else f"Missing required scope; expected one of: {', '.join(names)}"
    )

    async def refuse_agent_without_scope(request: Request) -> None:
        authority = getattr(request.state, "authority", None)
        if authority is None or authority.kind != "agent":
            return
        if "admin" in authority.scopes or authority.scopes & required:
            return
        (on_refusal or _handle_agent_error)(AgentPermissionError(message))

    refuse_agent_without_scope.agent_scopes = required
    return refuse_agent_without_scope


def require_agent_write(
    on_refusal: Callable[[AgentPermissionError], NoReturn] | None = None,
) -> Callable[[Request], Any]:
    """Refuse an agent that holds no task write scope, as the task and planning-task writes do."""
    return require_agent_scopes(
        *(scope for scope in AGENT_TASK_WRITE_SCOPES if scope != "admin"), on_refusal=on_refusal
    )


def _refuse_structured(exc: AgentPermissionError) -> NoReturn:
    _handle_agent_error(exc, structured=True)


async def require_pm_operator(request: Request):
    authority = require_workspace_admin_authority(getattr(request.state, "authority", None))
    if authority.kind == "agent" or authority.source == "agent_bootstrap":
        raise AuthorityError("operator_required", "A workspace operator manages PM connections and ownership.")
    return authority


PMOperator = Annotated[Any, Depends(require_pm_operator)]
AgentRequestDB = Annotated[AsyncSession, Depends(get_db, scope="function")]


@router.get("/agent/actors/{actor_id}/pm-harnesses", response_model=PMHarnessStatus)
async def list_actor_pm_harnesses(actor_id: int, db: AgentRequestDB, operator: PMOperator):
    """Read the connection and writing session state of a configured PM."""
    try:
        return await PMHarnessService(db).status(actor_id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/actors/{actor_id}/pm-harnesses", response_model=PMHarnessHandoff, status_code=201,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def attach_actor_pm_harness(actor_id: int, data: PMHarnessAttach, db: AgentRequestDB, operator: PMOperator):
    """Send a one-time enrollment grant to the private credential folder."""
    try:
        return await PMHarnessService(db).attach(actor_id, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.delete(
    "/agent/actors/{actor_id}/pm-harnesses/{installation_id}", status_code=204,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def revoke_actor_pm_harness(actor_id: int, installation_id: InstallationId, db: AgentRequestDB, operator: PMOperator):
    """Revoke one registration and every session issued to it."""
    try:
        await PMHarnessService(db).revoke(actor_id, installation_id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/me/pm-harnesses", response_model=PMHarnessStatus)
async def get_my_pm_harnesses(actor: Annotated[AgentActor, Depends(get_agent_actor)], db: AgentRequestDB):
    """Read the current writing generation before explicitly taking control."""
    try:
        return await PMHarnessService(db).status(actor.id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/pm-harnesses/{installation_id}/enroll", response_model=PMHarnessRead,
    dependencies=[Depends(require_agent_scopes("planning:write", on_refusal=_refuse_structured))],
)
async def enroll_my_pm_harness(
    installation_id: InstallationId, data: PMHarnessEnrollment,
    actor: Annotated[AgentActor, Depends(get_agent_actor)], db: AgentRequestDB,
):
    """Exchange the PM key and one-time grant for a bound installation."""
    try:
        return await PMHarnessService(db).enroll(actor.id, installation_id, data, raw_key=db.info["agent_request_key"])
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/pm-harnesses/{installation_id}/activate", response_model=PMHarnessWriter,
    dependencies=[Depends(require_agent_scopes("planning:write", on_refusal=_refuse_structured))],
)
async def activate_my_pm_harness(
    installation_id: InstallationId, data: PMHarnessActivation,
    actor: Annotated[AgentActor, Depends(get_agent_actor)], db: AgentRequestDB,
):
    """Open a writing session for the selected installation at an observed generation."""
    try:
        return await PMHarnessService(db).activate(actor.id, installation_id, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/team-setup/teams/{topology_key}/project-owners", response_model=tuple[PMProjectOwnerRead, ...])
async def list_agent_team_project_owners(topology_key: str, db: AgentRequestDB, operator: PMOperator):
    """Read the team's delegated projects and ownership revisions."""
    try:
        return await PMOwnershipService(db).list(topology_key)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.put(
    "/agent/team-setup/teams/{topology_key}/project-owners/{project_id}", response_model=PMProjectOwnerRead,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def set_agent_team_project_owner(
    topology_key: str, project_id: int, data: PMProjectOwnerUpdate, db: AgentRequestDB, operator: PMOperator,
):
    """Assign one project to a configured PM in the team."""
    try:
        return await PMOwnershipService(db).update(
            topology_key, project_id, data, require_manager=get_settings().workchord_auth_mode == "managed",
            authority=operator,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.put(
    "/agent/team-setup/teams/{topology_key}/primary-pm", response_model=AgentTeamSetupTarget,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def transfer_agent_team_primary_pm(topology_key: str, data: PMPrimaryTransfer, db: AgentRequestDB, operator: PMOperator):
    """Transfer team-wide authority to an already connected PM."""
    try:
        return await PMOwnershipService(db).transfer_primary(topology_key, data, authority=operator)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


def _admin_header_actor() -> AgentActor:
    """Build a transient actor for authenticated human control-plane access."""
    return AgentActor(
        id=0,
        name=ADMIN_KEY_PRINCIPAL_NAME,
        display_name="Admin API Key",
        api_key_hash="admin",
        scopes=json.dumps(["admin"]),
        enabled=True,
        created_at=utc_now(),
    )


def _person_admin_actor(principal_id: int, display_name: str) -> AgentActor:
    """Build a transient actor for a signed-in workspace admin acting in person.

    It names the person's principal, so agent-service records keyed by the actor
    (team-setup apply runs, for one) are attributed to that person, not the key.
    """
    return AgentActor(
        id=0,
        name=person_operator_name(principal_id),
        display_name=display_name,
        api_key_hash="admin",
        scopes=json.dumps(["admin"]),
        enabled=True,
        created_at=utc_now(),
    )


def admin_reader_actor(stored: AgentActor) -> AgentActor:
    """Build the transient actor an agent reads as on one admin:read request.

    It carries the stored actor's identity and only the read scopes the admin
    read services check, never admin; it is not added to the session.
    """
    reader = AgentActor(
        id=stored.id,
        name=stored.name,
        display_name=stored.display_name,
        api_key_hash="admin-read",
        scopes=json.dumps([ADMIN_READ_SCOPE, *ADMIN_READ_SERVICE_SCOPES]),
        enabled=True,
        role=stored.role,
        created_at=stored.created_at,
    )
    reader.admin_reader = True
    return reader


async def workspace_admin_actor(db, authority) -> AgentActor | None:
    """The actor agent-service code acts as for a workspace admin, or None.

    A stored agent actor acts as itself, a signed-in person as their own
    transient actor, and the admin key as the key's transient actor. A
    read-only credential gets one here only to read: the transport and the
    write guard refuse its writes.
    """
    if not is_workspace_admin(authority, write=False):
        return None
    if authority.admin_read:
        return admin_reader_actor(await db.get(AgentActor, authority.actor_id))
    if authority.actor_id is not None:
        return await db.get(AgentActor, authority.actor_id)
    if authority.kind == "human" and authority.principal_id is not None:
        from app.authority import internal_authority
        from app.models.identity import Principal
        with internal_authority(db):
            principal = await db.get(Principal, authority.principal_id)
        return _person_admin_actor(authority.principal_id, principal.display_name if principal else "Workspace admin")
    return _admin_header_actor()


def refuse_person_without_role(authority, message: str, *, variant: str) -> None:
    """Refuse a signed-in person, or the trusted-local browser, that lacks the workspace role.

    Their credential is valid, so the answer is 403 with a coded refusal and its next step, not
    401: a 401 tells the browser the session ended. Without a person this returns and the caller
    keeps its 401 for a missing or invalid credential.
    """
    if authority is None or authority.kind not in {"human", "local"}:
        return
    extra: dict[str, Any] = {"next_step": next_step_for(WORKSPACE_ROLE_REQUIRED, variant=variant)}
    if authority.principal_id is not None:
        extra["principal_id"] = authority.principal_id
    raise AuthorityError(WORKSPACE_ROLE_REQUIRED, message, status.HTTP_403_FORBIDDEN, extra=extra)


async def get_agent_admin_actor(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    admin_api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None,
) -> AgentActor:
    """Authenticate a workspace admin, a stored admin actor, or the bootstrap provisioning key."""
    agent_api_key = agent_api_key or service.db.info.get("agent_request_key")
    actor = await workspace_admin_actor(service.db, service.db.info.get("authority"))
    if actor is not None:
        return actor
    if admin_api_key_is_valid(admin_api_key):
        return _admin_header_actor()
    if agent_api_key:
        actor = await service.authenticate(agent_api_key)
        if actor:
            return actor
        bootstrap_actor = service.authenticate_bootstrap_key(agent_api_key)
        if bootstrap_actor:
            return bootstrap_actor
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or disabled agent API key",
        )
    refuse_person_without_role(service.db.info.get("authority"), "Agent administration needs the owner or operator"
                               " workspace role.", variant="ask_for_workspace_admin")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=f"Missing or invalid {ADMIN_API_KEY_HEADER} or X-Agent-API-Key header",
    )


async def require_agent_read_access(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    admin_api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None,
) -> None:
    """Allow pipeline reads from a workspace admin or a scoped agent key."""
    agent_api_key = agent_api_key or service.db.info.get("agent_request_key")
    if admin_api_key_is_valid(admin_api_key):
        return
    if is_workspace_admin(service.db.info.get("authority"), write=False):
        return
    if not agent_api_key:
        refuse_person_without_role(service.db.info.get("authority"), "Reading agent run traces needs the owner or"
                                   " operator workspace role.", variant="ask_for_workspace_admin")
        if not get_settings().workchord_admin_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Admin API key is not configured.",
            )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Missing or invalid {ADMIN_API_KEY_HEADER} or X-Agent-API-Key header",
        )
    actor = await service.authenticate(agent_api_key)
    if not actor:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or disabled agent API key",
        )
    try:
        require_scope(actor, "planning:read")
    except AgentPermissionError as exc:
        _handle_agent_error(exc)


def _reads_work_as_person(authority) -> bool:
    """A person, a trusted-local browser or a paired observer that can read some work."""
    return authority is not None and authority.kind in {"human", "local"} and (
        authority.is_local_person or authority.workspace_role is not None or bool(authority.projects))


async def require_pipeline_read_access(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    admin_api_key: Annotated[Optional[str], Header(alias=ADMIN_API_KEY_HEADER)] = None,
) -> None:
    """The pipeline is a view of work: people read it on the same rule as Tasks.

    Its task records are scoped to what the reader can see; run traces stay behind
    the admin or agent key.
    """
    authority = service.db.info.get("authority")
    if _reads_work_as_person(authority):
        return
    if not agent_api_key:
        refuse_person_without_role(authority, "Reading the agent pipeline needs a project role or a workspace role.",
                                   variant="ask_for_project_or_workspace_role")
    await require_agent_read_access(service, agent_api_key, admin_api_key)


async def get_assignment_reader(
    service: Annotated[AgentService, Depends(get_agent_service)],
    api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
) -> AgentActor | None:
    """An agent key reads assignments as its actor; None means a person reads them.

    Without an agent key, people read assignments on the pipeline's rule: the
    assignments of tasks they can see. Operators read all of them.
    """
    if api_key:
        return await get_agent_actor(service, api_key)
    authority = service.db.info.get("authority")
    if _reads_work_as_person(authority) or authority is not None and authority.operator:
        return None
    refuse_person_without_role(authority, "Reading agent assignments needs a project role or a workspace role.",
                               variant="ask_for_project_or_workspace_role")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Missing X-Agent-API-Key header",
    )


async def get_topology_reader(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
) -> AgentActor | None:
    """An agent key reads the team on the status rule; None means a person reads it.

    The team is workspace-wide, so people need a workspace role, a trusted-local
    browser, or operator access; a project role alone does not admit them.
    """
    agent_api_key = agent_api_key or service.db.info.get("agent_request_key")
    if agent_api_key:
        return await get_agent_admin_actor(service, agent_api_key, None)
    authority = service.db.info.get("authority")
    if authority is not None and (authority.operator or authority.kind in {"human", "local"} and (
            authority.is_local_person or authority.workspace_role is not None)):
        return None
    refuse_person_without_role(authority, "Reading the agent team needs a workspace role; a project role alone does not"
                               " admit you.", variant="ask_for_workspace_role")
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Reading the agent team needs a workspace role or an agent key.",
    )


def _handle_agent_error(exc: Exception, *, structured: bool = False) -> NoReturn:
    """Convert service errors to HTTP errors."""
    if isinstance(exc, AgentPermissionError):
        detail: Any
        if structured and isinstance(exc, AgentTeamSetupPermissionError):
            # A setup refusal carries its own context and the code's next step.
            detail = exc.detail()
        elif structured:
            detail = {"code": getattr(exc, "code", "agent_permission_denied"), "message": str(exc)}
        else:
            detail = str(exc)
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    if isinstance(exc, AgentRoutingConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail())
    if isinstance(exc, AgentTeamSetupConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail())
    if isinstance(exc, TaskVersionConflictError):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail())
    if isinstance(exc, AgentConflictError):
        detail = (
            {"code": "agent_state_conflict", "message": str(exc)}
            if structured
            else str(exc)
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    if is_plain_lookup_error(exc):
        detail = (
            {"code": "agent_resource_not_found", "message": str(exc)}
            if structured
            else str(exc)
        )
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    if isinstance(exc, ReviewRefused):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail() if structured else str(exc))
    if isinstance(exc, ValueError):
        detail = (
            {"code": "agent_validation_error", "message": str(exc)}
            if structured
            else str(exc)
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
    raise exc


# The command context names its fields; a client knows the headers, as in the 422 for a missing one.
_COMMAND_HEADERS = {
    "idempotency_key": "Idempotency-Key",
    "rationale": "X-Agent-Rationale",
    "correlation_id": "X-Correlation-ID",
}


def _handle_team_setup_error(exc: Exception) -> NoReturn:
    """Convert a team setup error, naming each broken rule of a 400 in ``detail.errors``.

    A rule a request breaks inside the service (a command header, a size limit) answers 400 with the same items a
    422 lists, so a client never matches the English message. Every other error keeps its envelope.
    """
    errors: list[dict[str, Any]] = []
    if isinstance(exc, ValidationError):
        errors = [validation_error_item(error) for error in exc.errors(include_url=False)]
        if exc.title == AgentPlanningCommandContext.__name__:
            for error in errors:
                error["loc"] = ["header", _COMMAND_HEADERS[error["loc"][0]]]
    elif isinstance(exc, ManifestRuleError):
        errors = [validation_error_item({"loc": (), "msg": str(exc), "ctx": {"error": exc}})]
    if errors:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "agent_validation_error", "message": str(exc), "errors": errors},
        )
    _handle_agent_error(exc, structured=True)


def _claim_response(service: AgentService, task) -> TaskClaimResponse:
    claim_expires_at = task.claim_expires_at
    claim_id = task.claim_id
    claim_generation = task.claim_generation
    if claim_expires_at is None or claim_id is None or claim_generation < 1:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Task claim did not receive a complete fence and expiration timestamp",
        )
    return TaskClaimResponse(
        task=service.task_service.task_to_response(task),
        claim_expires_at=claim_expires_at,
        claim_id=claim_id,
        claim_generation=claim_generation,
    )


def _actor_response(actor: AgentActor) -> AgentActorResponse:
    return AgentActorResponse(
        id=actor.id,
        name=actor.name,
        display_name=actor.display_name,
        scopes=actor_scopes(actor),
        enabled=actor.enabled,
        lifecycle_state=actor.lifecycle_state or (
            "active" if actor.enabled else "disabled"
        ),
        role=actor.role,
        profile_id=actor.profile_id,
        work_policy=actor.work_policy or "assigned_only",
        max_parallel_work=actor.max_parallel_work or 1,
        queue_revision=actor.queue_revision or 1,
        created_at=actor.created_at,
        last_seen_at=actor.last_seen_at,
    )


@router.get("/agent/capabilities", response_model=AgentCapabilitiesResponse)
async def get_agent_capabilities(
    request: Request,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    bundle_service: Annotated[
        AgentSkillBundleService, Depends(get_agent_skill_bundle_service)
    ],
):
    """Return the authenticated actor and supported agent contract features."""
    if service.db is None:
        rollout_status = AgentRoutingRolloutService().status()
    else:
        topology_readiness = await AgentTeamSetupService(
            service.db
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
    features.extend((await domain_capabilities(getattr(service, "db", None)))["features"])
    recommended_skills: dict[str, str] = {}
    catalog_version = None
    catalog_url = None
    discovery_url = None
    settings = get_settings()
    if settings.agent_skill_bundles_public or actor_has_scope(actor, "skills:read"):
        try:
            catalog = SkillBundleCatalogResponse.model_validate_json(
                bundle_service.catalog_payload().content
            )
        except SkillBundleArtifactError:
            logger.warning(
                "Agent skill catalog is unavailable; omitting bundle capabilities",
                exc_info=True,
            )
        else:
            features.append("skill-bundles-v1")
            catalog_version = catalog.catalog_version
            catalog_url = f"{settings.api_prefix.rstrip('/')}/agent/skill-bundles"
            discovery_url = "/.well-known/workchord-agent-skills.json"
            for skill in catalog.skills:
                recommended_skills[skill.role] = f"{skill.name}@{skill.version}"
    return AgentCapabilitiesResponse(
        server_version=request.app.version,
        api_contract="workchord-agent/v1",
        actor=service.actor_response(actor),
        scopes=actor_scopes(actor),
        lease_limits={"minimum_seconds": 60, "default_seconds": 3600, "maximum_seconds": 86400},
        features=features,
        recommended_skills=recommended_skills,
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
        access_notice=project_access_notice(getattr(request.state, "authority", None)),
    )


@router.post(
    "/agent/team-setup/validate",
    response_model=AgentTeamValidateResponse,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def validate_agent_team_master(
    data: AgentTeamManifestRequest,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
):
    """Validate a secret-free master and current package/server compatibility."""
    try:
        return await service.validate(actor, data)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.post(
    "/agent/team-setup/plan",
    response_model=AgentTeamReconciliationPlan,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def plan_agent_team_reconciliation(
    data: AgentTeamPlanRequest,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
):
    """Build the secret-free reconciliation plan."""
    try:
        return await service.plan(actor, data)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.post(
    "/agent/team-setup/apply",
    response_model=AgentTeamApplyResponse,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def apply_agent_team_reconciliation(
    data: AgentTeamApplyRequest,
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Apply only the exact approved action IDs from the current plan."""
    try:
        command = AgentPlanningCommandContext(
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
        result = await service.apply(actor, data, command=command)
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return result


@router.post(
    "/agent/team-setup/connection/plan",
    response_model=AgentTeamReconciliationPlan,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def plan_agent_team_connection(
    request: Request,
    data: AgentTeamConnectPlanRequest,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Review the connection of one agent against the saved topology."""
    try:
        return await service.plan_connection(actor, data, server_url=external_server_url(request))
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.post(
    "/agent/team-setup/connection/apply",
    response_model=AgentTeamApplyResponse,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def apply_agent_team_connection(
    request: Request,
    response: Response,
    data: AgentTeamConnectApplyRequest,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Apply the one reviewed connection."""
    try:
        command = AgentPlanningCommandContext(
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
        result = await service.apply_connection(actor, data, command=command, server_url=external_server_url(request))
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return result


@router.get("/agent/team-setup/starting-points", response_model=AgentTeamStartingPoints)
async def get_agent_team_starting_points(
    request: Request,
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
    topology_key: Annotated[str | None, Query(pattern=STABLE_KEY_PATTERN)] = None,
):
    """The applied manifest and a catalog-filled template, so setup never starts from an empty object."""
    try:
        result = await service.starting_points(actor, server_url=external_server_url(request), topology_key=topology_key)
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "private, no-store"
    return result


async def require_team_removal_operator(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
) -> AgentActor:
    authority = require_workspace_admin_authority(db.info.get("authority"))
    if authority.kind == "agent" or authority.source == "agent_bootstrap":
        raise AuthorityError("operator_required", "Removing an agent team requires a workspace operator.")
    return await workspace_admin_actor(db, authority)


@router.get("/agent/team-setup/teams", response_model=list[AgentTeamDirectoryTeam])
async def list_agent_team_setup_targets(
    response: Response,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Find saved teams even when readiness cannot be read."""
    response.headers["Cache-Control"] = "private, no-store"
    return await service.list_setup_targets()


@router.put(
    "/agent/team-setup/teams/{topology_key}/name",
    response_model=AgentTeamDirectoryEntry,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def rename_agent_team(
    topology_key: str,
    data: AgentTeamRename,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Change a team's display name."""
    try:
        return await service.rename_team(operator, topology_key, data)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.get("/agent/team-setup/teams/{topology_key}/removal", response_model=AgentTeamRemovalPreview)
async def preview_agent_team_removal(
    topology_key: str,
    response: Response,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Preview removal using the stored team and its actual membership."""
    response.headers["Cache-Control"] = "private, no-store"
    try:
        return await service.preview_removal(topology_key)
    except NotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.get(
    "/agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal",
    response_model=AgentTeamWaitingRemovalPreview,
)
async def preview_waiting_agent_removal(
    topology_key: str,
    actor_key: str,
    response: Response,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Review retirement of one waiting member of the selected team."""
    response.headers["Cache-Control"] = "private, no-store"
    try:
        return await service.preview_waiting_removal(topology_key, actor_key)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.post(
    "/agent/team-setup/teams/{topology_key}/waiting/{actor_key}/removal",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def remove_waiting_agent(
    topology_key: str,
    actor_key: str,
    data: AgentTeamRemovalConfirmation,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Retire the reviewed member while preserving its historical actor record."""
    try:
        await service.remove_waiting_member(operator, topology_key, actor_key, data.revision)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.post(
    "/agent/team-setup/teams/{topology_key}/removal",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def remove_agent_team(
    topology_key: str,
    data: AgentTeamRemovalConfirmation,
    operator: Annotated[AgentActor, Depends(require_team_removal_operator)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
):
    """Remove only the reviewed team and release work held by its actors."""
    try:
        await service.remove_team(operator, topology_key, data.revision)
    except Exception as exc:
        _handle_team_setup_error(exc)


@router.get(
    "/agent/team-setup/topology",
    response_model=AgentTeamTopologyResponse,
)
async def get_agent_team_topology(
    response: Response,
    reader: Annotated[AgentActor | None, Depends(get_topology_reader)],
    service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)],
    topology_key: Annotated[Optional[str], Query()] = None,
):
    """Return team members, roles, model binding keys and runtime references; never credentials."""
    try:
        result = await service.topology(reader, topology_key=topology_key)
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "private, no-store"
    return result


@router.get(
    "/agent/team-setup/status",
    response_model=AgentTeamStatusResponse,
)
async def get_agent_team_setup_status(
    request: Request,
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
    topology_key: Annotated[Optional[str], Query()] = None,
):
    """Return backend-derived desired, configured, and runtime readiness."""
    try:
        result = await service.status(actor, topology_key=topology_key)
    except Exception as exc:
        _handle_team_setup_error(exc)
    result = with_access_notice(result, getattr(request.state, "authority", None))
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Pragma"] = "no-cache"
    return result


@router.get(
    "/agent/team-setup/report",
    response_model=AgentTeamSetupReport,
)
async def get_agent_team_setup_report(
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
    topology_key: Annotated[Optional[str], Query()] = None,
):
    """Export a bounded report derived from redacted authoritative status."""
    try:
        result = await service.report(actor, topology_key=topology_key)
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "private, no-store"
    response.headers["Pragma"] = "no-cache"
    return result


@router.post(
    "/agent/team-setup/members/{actor_key}/runtime-identity/acknowledge-change",
    response_model=AgentTeamRuntimeIdentityChangeReceipt,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def acknowledge_agent_team_runtime_identity_change(
    actor_key: str,
    data: AgentTeamRuntimeIdentityChangeAcknowledgement,
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Settle a member's changed runtime identity: an operator names the member and both identities."""
    try:
        command = AgentPlanningCommandContext(
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
        result = await service.acknowledge_runtime_identity_change(
            actor, actor_key, data, command=command
        )
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "no-store"
    return result


@router.post(
    "/agent/team-setup/onboarding/acknowledge",
    response_model=AgentTeamRuntimeAcknowledgementResponse,
)
async def acknowledge_agent_team_runtime(
    data: AgentTeamRuntimeAcknowledgement,
    response: Response,
    service: Annotated[
        AgentTeamSetupService, Depends(get_agent_team_setup_service)
    ],
    api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
):
    """Accept the restricted exact handoff acknowledgement during onboarding."""
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Agent-API-Key header",
        )
    try:
        result = await service.acknowledge_runtime(api_key, data)
    except Exception as exc:
        _handle_team_setup_error(exc)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    return result


@router.post(
    "/agent/actors",
    response_model=AgentActorCreatedResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("admin"))],
)
async def create_agent_actor(
    data: AgentActorCreate,
    response: Response,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
):
    """Create an agent actor. Requires admin scope."""
    try:
        require_scope(actor, "admin")
        created, api_key, binding = await service.create_actor(
            data,
            principal=actor,
        )
    except Exception as exc:
        _handle_agent_error(exc)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    base = _actor_response(created).model_dump()
    return AgentActorCreatedResponse(
        **base,
        api_key=api_key,
        model_binding_id=binding.id if binding is not None else None,
        model_binding_revision=(
            binding.revision if binding is not None else None
        ),
        model_catalog_key=(
            data.model_binding.model_catalog_key
            if data.model_binding is not None
            else None
        ),
    )


@router.get("/agent/actors", response_model=list[AgentActorRosterItem])
async def list_agent_actors(
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    include_disabled: Annotated[bool, Query()] = False,
    directory_only: Annotated[bool, Query()] = False,
):
    """Return the secret-free actor roster for scoped PM planning."""
    try:
        return await service.list_actor_roster(
            actor,
            include_disabled=include_disabled, directory_only=directory_only,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.patch(
    "/agent/actors/{actor_id}",
    response_model=AgentActorResponse,
    dependencies=[Depends(require_agent_scopes("admin", on_refusal=_refuse_structured))],
)
async def update_agent_actor(
    actor_id: int,
    data: AgentActorUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_admin_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    drain_held_work: Annotated[bool, Query()] = False,
):
    """Update non-secret actor policy and profile metadata. Requires admin scope.

    Disabling an actor that holds work, or disabling it again, is refused with the
    work listed, unless drain_held_work releases that work in the same transaction
    as the update. drain_held_work also drains an actor that is already disabled.
    """
    try:
        require_scope(actor, "admin")
        if await service.db.get(AgentActor, actor_id) is None:
            raise NotFoundError("Agent actor not found")
        return await service.update_actor(actor, actor_id, data, drain_held_work=drain_held_work)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get(
    "/agent/tasks/{task_id}/reviewer-feasibility",
    response_model=ReviewerFeasibility,
    dependencies=[Depends(require_agent_scopes("planning:read", on_refusal=_refuse_structured))],
)
async def get_reviewer_feasibility(
    task_id: int,
    data: Annotated[ReviewerFeasibilityRequest, Query()],
    service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)],
):
    """Check a proposed reviewer before execution or recovery. Never authorizes dispatch or review."""
    # The request key was authenticated without touching presence. Do not refresh it for this read.
    authority = service.db.info.get("authority")
    if not authority or authority.kind != "agent" or not service.db.info.get("agent_request_key"):
        refuse_person_without_agent_key(authority)
        raise HTTPException(status_code=401, detail="A PM agent credential is required")
    actor = await service.db.get(AgentActor, authority.actor_id)
    try:
        return await service.reviewer_feasibility(task_id, actor, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/tasks/{task_id}/routing-preview",
    response_model=AgentRoutingPreviewResponse,
    dependencies=[Depends(require_agent_scopes(*_ROUTING_READ_SCOPES, on_refusal=_refuse_structured))],
)
async def preview_task_routing(
    task_id: int,
    data: AgentRoutingPreviewCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)],
):
    """Preview candidates without mutating task or assignment state."""
    try:
        return await service.preview_task_routing(task_id, actor, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/assignments",
    response_model=AgentTaskAssignmentResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("assignments:write", on_refusal=_refuse_structured))],
)
async def create_agent_assignment(
    data: ModelAwareAgentTaskAssignmentCreate | AgentTaskAssignmentCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Dispatch one task to an exact actor using PM assignment scope."""
    try:
        return await service.create_assignment(
            actor,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/assignments/page", response_model=AgentAssignmentPage)
async def list_agent_assignments_page(
    actor: Annotated[AgentActor | None, Depends(get_assignment_reader)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    task_id: Optional[int] = Query(default=None, ge=1),
    actor_id: Optional[int] = Query(default=None, ge=1),
    purpose: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    limit: int = Query(default=200, ge=1, le=500),
    cursor: Optional[str] = Query(default=None, max_length=256),
):
    """Read every assignment of the caller's scope, one stable page at a time.

    Same filters, scope and projection as the plain listing. Pages are ordered by
    assignment id, not queue order. Follow next_cursor until has_more is false;
    every row present for the whole read is returned exactly once, even if its
    rank or actor changes meanwhile. Rows created during the read may appear.
    """
    try:
        if actor is None:
            return await service.list_assignments_for_people_page(
                task_id=task_id, actor_id=actor_id, purpose=purpose,
                state=state, limit=limit, cursor=cursor,
            )
        return await service.list_assignments_page(
            actor, task_id=task_id, actor_id=actor_id, purpose=purpose,
            state=state, limit=limit, cursor=cursor,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get(
    "/agent/assignments",
    response_model=list[AgentTaskAssignmentResponse] | list[AgentAssignmentReadItem],
)
async def list_agent_assignments(
    actor: Annotated[AgentActor | None, Depends(get_assignment_reader)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    task_id: Optional[int] = Query(default=None, ge=1),
    actor_id: Optional[int] = Query(default=None, ge=1),
    purpose: Optional[str] = Query(default=None),
    state: Optional[str] = Query(default=None),
    limit: int = Query(default=200, ge=1, le=500),
):
    """List durable assignments within the caller's authorized queue boundary.

    An agent key gets the full projection for its queue boundary. A person gets
    the assignments of the tasks they can see, without routing evidence.
    """
    try:
        if actor is None:
            return await service.list_assignments_for_people(
                task_id=task_id,
                actor_id=actor_id,
                purpose=purpose,
                state=state,
                limit=limit,
            )
        return await service.list_assignments(
            actor,
            task_id=task_id,
            actor_id=actor_id,
            purpose=purpose,
            state=state,
            limit=limit,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.patch(
    "/agent/assignments/{assignment_id}",
    response_model=AgentTaskAssignmentResponse,
    dependencies=[Depends(require_agent_scopes("assignments:write", on_refusal=_refuse_structured))],
)
async def update_agent_assignment(
    assignment_id: int,
    data: ModelAwareAgentTaskAssignmentUpdate | AgentTaskAssignmentUpdate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Reassign, reorder, or cancel queued work using PM assignment scope."""
    try:
        return await service.update_assignment(
            assignment_id,
            actor,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/tasks/ready", response_model=list[TaskResponse])
@with_acceptance_state
async def list_ready_tasks(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    iteration_id: Optional[int] = None,
    tags: Annotated[Optional[list[str]], Query()] = None,
    priority_min: Optional[int] = Query(None, ge=1, le=10),
    priority_max: Optional[int] = Query(None, ge=1, le=10),
    assignee_id: Optional[int] = None,
    capabilities: Annotated[Optional[list[str]], Query()] = None,
    limit: int = Query(50, ge=1, le=200),
):
    """Return claimable tasks with satisfied dependencies."""
    try:
        tasks = await service.list_ready_tasks(
            actor,
            iteration_id=iteration_id,
            tags=tags,
            priority_min=priority_min,
            priority_max=priority_max,
            assignee_id=assignee_id,
            capabilities=capabilities,
            limit=limit,
        )
    except Exception as exc:
        _handle_agent_error(exc)
    return [service.task_service.task_to_response(task) for task in tasks]


@router.get("/agent/me/work", response_model=AgentWorkDecisionResponse)
async def get_my_agent_work(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    response: Response,
    limit: int = Query(20, ge=1, le=200),
    cursor: Optional[str] = None,
    if_none_match: Annotated[Optional[str], Header(alias="If-None-Match")] = None,
):
    """Return the server-authoritative resume, begin, wait, or recovery decision."""
    try:
        decision = await service.get_work(actor, limit=limit, cursor=cursor)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)
    etag = service.work_etag(decision, cursor=cursor, limit=limit)
    cache_headers = {"ETag": etag, "Cache-Control": "private, no-cache"}
    if decision.next_poll_after is not None:
        retry_after = max(
            1,
            int(
                (
                    decision.next_poll_after - utc_now()
                ).total_seconds()
            ),
        )
        cache_headers["Retry-After"] = str(retry_after)
    if _if_none_match_matches(if_none_match, etag):
        return Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=cache_headers)
    response.headers.update(cache_headers)
    return decision


@router.get("/agent/me/claims", response_model=list[dict[str, Any]])
async def list_my_agent_claims(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
):
    """Return claims currently owned by the authenticated actor."""
    try:
        return await service.list_my_claims(actor)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/me/runs", response_model=list[AgentRunResponse])
async def list_my_agent_runs(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    limit: int = Query(50, ge=1, le=200),
):
    """Return recent runs owned by the authenticated actor."""
    try:
        return await service.list_my_runs(actor, limit=limit)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get(
    "/agent/tasks/{task_id}/context",
    response_model=AgentTaskContextResponse,
)
async def get_agent_task_context(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    assignment_id: Optional[int] = None,
):
    """Return the complete assigned-task brief, dependencies, and timeline."""
    try:
        return await service.get_task_context(
            actor,
            task_id,
            assignment_id=assignment_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/work/begin",
    response_model=AgentWorkBeginResponse,
    dependencies=[Depends(require_agent_scopes("work:execute", on_refusal=_refuse_structured))],
)
async def begin_my_agent_work(
    data: ModelAwareAgentWorkBegin | AgentWorkBegin,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Atomically accept, fence, claim, run, and activate assigned work."""
    try:
        return await service.begin(
            actor,
            data,
            idempotency_key=idempotency_key,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/work/submit",
    response_model=AgentWorkTerminalResponse,
    dependencies=[Depends(require_agent_scopes("work:execute", on_refusal=_refuse_structured))],
)
async def submit_my_agent_work(
    data: AgentWorkSubmit,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Atomically submit evidence, resolve the task, and release assigned work."""
    try:
        return await service.submit(
            actor,
            data,
            idempotency_key=idempotency_key,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/runs/{run_id}/attest-retained-output",
    dependencies=[Depends(require_agent_scopes("work:execute", on_refusal=_refuse_structured))],
)
async def attest_my_retained_output(
    run_id: int, data: AgentRetainedOutputAttestation,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Record the original worker's present attribution of its checkpointed, interrupted output."""
    from app.services.retained_planning_output import attest_retained_output
    try:
        return await attest_retained_output(service.db,actor,run_id,data,idempotency_key=idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc,structured=True)


@router.post(
    "/agent/me/runs/{run_id}/harness-sessions",
    response_model=AgentRunHarnessSessionResponse,
    dependencies=[Depends(require_agent_scopes("runs:write", on_refusal=_refuse_structured))],
)
async def declare_my_run_harness_session(
    run_id: int,
    data: AgentHarnessSession,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
):
    """Declare a runtime session this actor works in while its run is running.

    Send the ``{kind, session_id}`` the runtime supplied. A run that began
    without one takes it as its first session; repeating a pair changes
    nothing; a resumed worker declares its new session, which follows the first.
    """
    try:
        return await service.declare_run_harness_session(run_id, actor, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/work/renew",
    response_model=AgentWorkBeginResponse,
    dependencies=[Depends(require_agent_scopes("work:execute", on_refusal=_refuse_structured))],
)
async def renew_my_agent_work(
    data: AgentWorkRenew,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Renew the current assignment fence and run heartbeat atomically."""
    try:
        return await service.renew_work(
            actor,
            data,
            idempotency_key=idempotency_key,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/me/maintenance-windows/current", response_model=dict[str, Any])
async def get_my_maintenance_window(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Return the open maintenance window and the caller's live claims it covers."""
    from app.services.maintenance_window_service import MaintenanceWindowService
    try:
        return await MaintenanceWindowService(db).current_for_actor(actor)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post("/agent/me/maintenance-windows/{window_id}/acknowledge", response_model=dict[str, Any])
async def acknowledge_maintenance_window(
    window_id: int,
    data: MaintenanceOwnerAcknowledgement,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Acknowledge a bounded window as the owner of one live claim, bound to its current fence."""
    from app.services.maintenance_window_service import MaintenanceWindowService
    try:
        return await MaintenanceWindowService(db).acknowledge(actor, window_id, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post("/agent/me/maintenance-windows/{window_id}/notice-receipt", response_model=dict[str, Any])
async def record_maintenance_notice_receipt(
    window_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
):
    """Record that this PM has received the maintenance notice."""
    from app.services.maintenance_window_service import MaintenanceWindowService
    try:
        return await MaintenanceWindowService(db).record_own_notice(actor, window_id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/work/fail",
    response_model=AgentWorkTerminalResponse,
    dependencies=[Depends(require_agent_scopes("work:execute", on_refusal=_refuse_structured))],
)
async def fail_my_agent_work(
    data: AgentWorkTerminal,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Atomically finish failed/canceled work and signal PM recovery."""
    try:
        return await service.fail(
            actor,
            data,
            idempotency_key=idempotency_key,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/me/reviews", response_model=AgentReviewQueueResponse)
async def get_my_agent_reviews(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    limit: int = Query(50, ge=1, le=200),
    cursor: Optional[str] = None,
):
    """Return verification-purpose assignments for the authenticated actor."""
    try:
        return await service.get_reviews(actor, limit=limit, cursor=cursor)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/reviews/{assignment_id}/harness-sessions",
    response_model=AgentReviewHarnessSessionResponse,
    dependencies=[Depends(require_agent_scopes("verification:write", on_refusal=_refuse_structured))],
)
async def declare_my_review_harness_session(
    assignment_id: int,
    data: AgentHarnessSession,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
):
    """Declare the runtime session this verifier reviews in, before its verdict.

    Send the ``{kind, session_id}`` the runtime supplied. Repeating a pair changes
    nothing; a resumed review declares its new session, which follows the first.
    """
    try:
        return await service.declare_review_harness_session(actor, assignment_id, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/reviews/verdict",
    response_model=AgentReviewVerdictResponse,
    dependencies=[Depends(require_agent_scopes("verification:write", on_refusal=_refuse_structured))],
)
async def submit_my_agent_review_verdict(
    data: AgentReviewVerdict,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Apply an independent pass/reject verdict and optional rework handoff."""
    try:
        return await service.review(
            actor,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/me/reviews/{assignment_id}/merge-approval", response_model=AgentMergeApprovalReceipt)
async def get_my_merge_approval(
    assignment_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
):
    """Read this reviewer's latest non-closing approval for a review assignment and whether it can close the task."""
    try:
        return await service.get_merge_approval(actor, assignment_id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/me/reviews/merge-close",
    response_model=AgentMergeCloseResponse,
    dependencies=[Depends(require_agent_scopes("verification:write", on_refusal=_refuse_structured))],
)
async def close_my_review_after_merge(
    data: AgentMergeClose,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Close the task from this reviewer's pending approval once its delivery merge is verified."""
    try:
        return await service.close_after_merge(
            actor, data, idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale, correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.get("/agent/recovery", response_model=AgentRecoveryListResponse)
async def list_agent_recovery_tasks(
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    limit: int = Query(50, ge=1, le=200),
    cursor: Optional[str] = None,
):
    """Return typed recovery diagnoses and exact optimistic ownership tuples."""
    try:
        return await service.list_recovery_tasks(actor, limit=limit, cursor=cursor)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/recovery/{task_id}/requeue",
    response_model=AgentRecoveryRequeueResponse,
    dependencies=[Depends(require_agent_scopes("recovery:write", on_refusal=_refuse_structured))],
)
async def requeue_agent_recovery_task(
    task_id: int,
    data: AgentRecoveryRequeue,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Reconcile stale execution ownership and dispatch ordered recovery work."""
    try:
        return await service.requeue_recovery(
            actor,
            task_id,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/recovery/{task_id}/estimate",
    response_model=AgentRetainedEstimateReceipt,
    dependencies=[Depends(require_agent_scopes("recovery:write", on_refusal=_refuse_structured))],
)
async def estimate_agent_retained_work_task(
    task_id: int,
    data: AgentRetainedEstimate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Review remaining delivery effort against an exact released run."""
    try:
        return await service.estimate_retained_work(
            actor,
            task_id,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/recovery/{task_id}/release",
    response_model=AgentRecoveryReleaseResponse,
    dependencies=[Depends(require_agent_scopes("recovery:write", on_refusal=_refuse_structured))],
)
async def release_agent_recovery_task(
    task_id: int,
    data: AgentRecoveryRelease,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """End stale execution ownership and leave the task active and unowned."""
    try:
        return await service.release_recovery(
            actor,
            task_id,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/actors/{actor_id}/drain",
    response_model=AgentActorDrainResponse,
    dependencies=[Depends(require_agent_scopes("recovery:write", on_refusal=_refuse_structured))],
)
async def drain_agent_actor(
    actor_id: int,
    data: AgentActorDrain,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Cancel one team actor's queued assignments and release its stale runs and claims."""
    try:
        return await service.drain_actor(
            actor,
            actor_id,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/projects/{project_id}/updates",
    response_model=AgentProjectUpdateResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("reports:write", on_refusal=_refuse_structured))],
)
async def create_agent_project_update(
    project_id: int,
    data: AgentProjectUpdateCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    rationale: Annotated[str, Header(alias="X-Agent-Rationale")],
    correlation_id: Annotated[str, Header(alias="X-Correlation-ID")],
    encoded_rationale: EncodedAgentRationale,
):
    """Append an evidence-backed project update with agent attribution."""
    try:
        return await service.create_project_update(
            actor,
            project_id,
            data,
            idempotency_key=idempotency_key,
            rationale=rationale if encoded_rationale is None else encoded_rationale,
            correlation_id=correlation_id,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/discoveries",
    response_model=AgentDiscoveryTriageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("triage:write", on_refusal=_refuse_structured))],
)
async def report_agent_discovery(
    data: AgentDiscoveryTriageCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentWorkService, Depends(get_agent_work_service)],
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
):
    """Report claim-bound out-of-scope work to PM-controlled Triage."""
    try:
        return await service.report_discovery(
            actor,
            data,
            idempotency_key=idempotency_key,
        )
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/tasks/{task_id}/claim",
    response_model=TaskClaimResponse,
    dependencies=[Depends(require_agent_scopes("tasks:write"))],
)
async def claim_task(
    task_id: int,
    data: TaskClaimRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Claim a task lease."""
    try:
        task = await service.claim_task(task_id, actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _claim_response(service, task)


@router.post(
    "/agent/tasks/{task_id}/renew",
    response_model=TaskClaimResponse,
    dependencies=[Depends(require_agent_scopes("tasks:write"))],
)
async def renew_task_claim(
    task_id: int,
    data: TaskClaimRequest,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Renew a task lease."""
    try:
        task = await service.renew_claim(task_id, actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return _claim_response(service, task)


@router.post(
    "/agent/tasks/{task_id}/release",
    response_model=TaskResponse,
    dependencies=[Depends(require_agent_scopes("tasks:write"))],
)
@with_acceptance_state
async def release_task_claim(
    task_id: int,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Release a task lease."""
    try:
        task = await service.release_claim(task_id, actor, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return service.task_service.task_to_response(task)


@router.post(
    "/agent/tasks",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_write())],
)
@with_acceptance_state
async def create_agent_task(
    iteration_id: int,
    data: AgentTaskCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Create a task on behalf of an agent."""
    try:
        task = await service.create_task(iteration_id, actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    return task


@router.patch(
    "/agent/tasks/{task_id}",
    response_model=TaskResponse,
    dependencies=[Depends(require_agent_write())],
)
@with_acceptance_state
async def patch_agent_task(
    task_id: int,
    data: AgentTaskPatch,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Patch a task with optimistic concurrency."""
    try:
        task = await service.patch_task(task_id, actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


@router.post(
    "/agent/tasks/{task_id}/events",
    response_model=TaskEventResponse,
    dependencies=[Depends(require_agent_scopes("events:write"))],
)
async def append_task_event(
    task_id: int,
    data: TaskEventCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Append a task checkpoint/progress event."""
    try:
        event = await service.append_task_event(task_id, actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return TaskEventResponse(
        id=event.id,
        task_id=event.task_id,
        actor_type=event.actor_type,
        actor_id=event.actor_id,
        event_type=event.event_type,
        payload=service.event_to_payload(event.payload),
        trace_id=event.trace_id,
        span_id=event.span_id,
        correlation_id=event.correlation_id,
        idempotency_key=event.idempotency_key,
        created_at=event.created_at,
    )


@router.post(
    "/agent/runs",
    response_model=AgentRunResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_agent_scopes("runs:write"))],
)
async def start_agent_run(
    data: AgentRunCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
    idempotency_key: Annotated[Optional[str], Header(alias="Idempotency-Key")] = None,
):
    """Start an agent run trace."""
    try:
        run = await service.start_run(actor, data, idempotency_key)
    except Exception as exc:
        _handle_agent_error(exc)
    return _run_response(service, run)


@router.post(
    "/agent/runs/{run_id}/events",
    response_model=AgentRunEventResponse,
    dependencies=[Depends(require_agent_scopes("runs:write"))],
)
async def append_agent_run_event(
    run_id: int,
    data: AgentRunEventCreate,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
):
    """Append an event to an agent run."""
    try:
        event = await service.append_run_event(run_id, actor, data)
    except Exception as exc:
        _handle_agent_error(exc)
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return AgentRunEventResponse(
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


@router.post(
    "/agent/runs/{run_id}/finish",
    response_model=AgentRunResponse,
    dependencies=[Depends(require_agent_scopes("runs:write"))],
)
async def finish_agent_run(
    run_id: int,
    data: AgentRunFinish,
    actor: Annotated[AgentActor, Depends(get_agent_actor)],
    service: Annotated[AgentService, Depends(get_agent_service)],
):
    """Finish an agent run trace."""
    try:
        run = await service.finish_run(run_id, actor, data)
    except Exception as exc:
        _handle_agent_error(exc)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Run not found")
    return _run_response(service, run)


def _run_response(service: AgentService, run) -> AgentRunResponse:
    return AgentRunResponse(
        id=run.id,
        task_id=run.task_id,
        actor_id=run.actor_id,
        assignment_id=run.assignment_id,
        claim_generation=run.claim_generation,
        status=run.status,
        trace_id=run.trace_id,
        model_binding_id=run.model_binding_id,
        model_binding_revision=run.model_binding_revision,
        configured_model_alias=run.configured_model_alias,
        resolved_model_id=run.resolved_model_id,
        model_trust_state=run.model_trust_state,
        model_match_basis=run.model_match_basis,
        model=run.model,
        tool_name=run.tool_name,
        metadata=service.event_to_payload(run.run_metadata),
        artifact_links=service.list_to_payload(run.artifact_links),
        commit_url=run.commit_url,
        pr_url=run.pr_url,
        summary=run.summary,
        error=run.error,
        started_at=run.started_at,
        ended_at=run.ended_at,
        heartbeat_at=run.heartbeat_at,
    )


def _run_detail_response(service: AgentService, run,
                         harness_sessions: list[tuple[str, str]] | None = None) -> AgentRunDetailResponse:
    events = [
        AgentRunEventResponse(
            id=evt.id,
            run_id=evt.run_id,
            event_type=evt.event_type,
            message=evt.message,
            payload=service.event_to_payload(evt.payload),
            trace_id=evt.trace_id,
            span_id=evt.span_id,
            correlation_id=evt.correlation_id,
            idempotency_key=evt.idempotency_key,
            created_at=evt.created_at,
        )
        for evt in run.events
    ]
    declared = None if harness_sessions is None else [
        AgentHarnessSession.model_construct(kind=kind, session_id=session_id)
        for kind, session_id in harness_sessions]
    return AgentRunDetailResponse(
        harness=declared[0] if declared else None,
        harness_sessions=declared,
        execution_provenance=run.execution_provenance,
        id=run.id,
        task_id=run.task_id,
        actor_id=run.actor_id,
        assignment_id=run.assignment_id,
        claim_generation=run.claim_generation,
        status=run.status,
        trace_id=run.trace_id,
        model_binding_id=run.model_binding_id,
        model_binding_revision=run.model_binding_revision,
        configured_model_alias=run.configured_model_alias,
        resolved_model_id=run.resolved_model_id,
        model_trust_state=run.model_trust_state,
        model_match_basis=run.model_match_basis,
        model=run.model,
        tool_name=run.tool_name,
        metadata=service.event_to_payload(run.run_metadata),
        artifact_links=service.list_to_payload(run.artifact_links),
        commit_url=run.commit_url,
        pr_url=run.pr_url,
        summary=run.summary,
        error=run.error,
        started_at=run.started_at,
        ended_at=run.ended_at,
        heartbeat_at=run.heartbeat_at,
        events=events,
    )


@router.get("/agent/pipeline", response_model=AgentPipelineResponse)
async def get_agent_pipeline(
    service: Annotated[AgentService, Depends(get_agent_service)],
    _: Annotated[None, Depends(require_pipeline_read_access)],
):
    """Retrieve all current tasks grouped by their agent pipeline columns."""
    cols = await service.get_pipeline()
    return AgentPipelineResponse(**cols)


@router.get("/agent/pipeline/page", response_model=AgentPipelinePage)
async def get_agent_pipeline_page(
    query: Annotated[AgentPipelinePageQuery, Query()],
    service: Annotated[AgentService, Depends(get_agent_service)],
    _: Annotated[None, Depends(require_pipeline_read_access)],
):
    """Return one Pipeline column page with counts for the authorized scope."""
    from app.services.pipeline_read_service import InvalidPipelineCursor, PipelineReadService

    try:
        return await PipelineReadService(service.db, service.task_service).page(query)
    except InvalidPipelineCursor as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/agent/runs", response_model=list[AgentRunReadItem])
async def list_agent_runs(
    service: Annotated[AgentService, Depends(get_agent_service)],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    task_id: Optional[int] = Query(default=None, ge=1),
    harness_kind: Optional[str] = Query(default=None, max_length=40),
    harness_session_id: Optional[str] = Query(default=None, max_length=255),
    status_filter: Optional[str] = Query(default=None, alias="status", max_length=50),
    actor_id: Optional[int] = Query(default=None, ge=1),
    limit: int = Query(default=50, ge=1, le=200),
):
    """List runs of the tasks the reader can see: status, model, harness session and declared usage.

    People read on the pipeline's rule, operators read all, and an agent key
    needs ``planning:read``. Run events and logs stay with run detail.
    ``harness_kind`` and ``harness_session_id`` match any session the run
    declared; given together, they must match the same declaration.
    """
    if agent_api_key:
        actor = await get_agent_actor(service, agent_api_key)
        try:
            require_scope(actor, "planning:read")
        except AgentPermissionError as exc:
            _handle_agent_error(exc)
    else:
        authority = service.db.info.get("authority")
        if not (_reads_work_as_person(authority) or authority is not None and authority.operator):
            refuse_person_without_role(authority, "Reading agent runs needs a project role or a workspace role.",
                                       variant="ask_for_project_or_workspace_role")
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to read runs.")
    return await AgentRunReadService(service.db).list(
        task_id=task_id, harness_kind=harness_kind, harness_session_id=harness_session_id,
        status=status_filter, actor_id=actor_id, limit=limit)


@router.get("/agent/runs/{run_id}", response_model=AgentRunDetailResponse)
async def get_agent_run_detail(
    run_id: int,
    service: Annotated[AgentService, Depends(get_agent_service)],
    _: Annotated[None, Depends(require_agent_read_access)],
):
    """Get the full details of an agent run including chronological trace events."""
    run = await service.get_run(run_id)
    if not run:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Agent run not found")
    sessions = await run_harness_sessions(service.db, [run])
    return _run_detail_response(service, run, sessions[run.id])


@router.get("/agent/runs/{run_id}/usage", response_model=ExecutionUsageResponse | None)
async def get_execution_usage(run_id: int, actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    try:
        return await ExecutionUsageService(db).latest(actor, run_id)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


@router.post(
    "/agent/runs/{run_id}/usage",
    response_model=ExecutionUsageResponse,
    dependencies=[Depends(require_agent_scopes(*EXECUTION_USAGE_WRITE_SCOPES, on_refusal=_refuse_structured))],
)
async def record_execution_usage(run_id: int, data: ExecutionUsageWrite, actor: Annotated[AgentActor, Depends(get_agent_actor)],
    db: Annotated[AsyncSession, Depends(get_db, scope="function")]):
    try:
        return await ExecutionUsageService(db).write(actor, run_id, data)
    except Exception as exc:
        _handle_agent_error(exc, structured=True)


def _refuse_agents(service_db, agent_api_key) -> None:
    authority = service_db.info.get("authority")
    if agent_api_key or authority is not None and authority.kind == "agent":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Runtime observations are advisory and are not available to agents.",
        )


async def refuse_agent_observers(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
) -> None:
    """Refuse an agent before an observation's body is read; no agent scope admits one."""
    _refuse_agents(db, agent_api_key)


@router.post(
    "/agent/observations",
    response_model=AgentRuntimeObservationResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(refuse_agent_observers)],
)
async def record_runtime_observation(
    data: AgentRuntimeObservationCreate,
    response: Response,
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
):
    """Record what an independent observer saw of a runtime session; advisory, never used for dispatch."""
    _refuse_agents(db, agent_api_key)
    row, created = await RuntimeObservationService(db).record(data)
    if not created:
        response.status_code = status.HTTP_200_OK
    response.headers["Cache-Control"] = "no-store"
    return row


@router.get(
    "/agent/observations",
    response_model=list[AgentRuntimeObservationResponse],
)
async def list_runtime_observations(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    agent_api_key: Annotated[Optional[str], Header(alias="X-Agent-API-Key")] = None,
    task_id: Optional[int] = Query(default=None, ge=1),
    run_id: Optional[int] = Query(default=None, ge=1),
    harness_kind: Optional[str] = Query(default=None, max_length=40),
    harness_session_id: Optional[str] = Query(default=None, max_length=255),
    limit: int = Query(default=100, ge=1, le=500),
):
    """People, observers and operators read observations of tasks they can see; agents cannot."""
    _refuse_agents(db, agent_api_key)
    authority = db.info.get("authority")
    if not (_reads_work_as_person(authority) or authority is not None and authority.operator):
        refuse_person_without_role(authority, "Reading runtime observations needs a project role or a workspace role.",
                                   variant="ask_for_project_or_workspace_role")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Sign in to read observations.")
    return await RuntimeObservationService(db).list(task_id=task_id, run_id=run_id, harness_kind=harness_kind,
                                                    harness_session_id=harness_session_id, limit=limit)


@router.post(
    "/agent/observations/cleanup",
    response_model=AgentRuntimeObservationCleanupResponse,
)
async def cleanup_runtime_observations(
    db: Annotated[AsyncSession, Depends(get_db, scope="function")],
    limit: int = Query(default=500, ge=1, le=5000),
):
    """Remove a bounded batch of observations older than AGENT_OBSERVATION_RETENTION_DAYS (operators)."""
    return await RuntimeObservationService(db).cleanup(limit=limit)
