"""MCP server facade for external LLM-agent integrations."""
import argparse
import asyncio
import json
import os
import sys
from contextlib import asynccontextmanager, redirect_stdout
from contextvars import ContextVar
from decimal import Decimal
from collections.abc import Mapping
from typing import Annotated, Any, AsyncIterator, Callable, Literal, Optional

from mcp.server.fastmcp import FastMCP
from app.commands import command_transaction, AggregateVersionConflict, HierarchyScopeError, PlanningConflict
from app.refusal_next_steps import ReviewRefused
from app.authority import AGENT_TASK_READ_SCOPES, AGENT_TASK_WRITE_SCOPES, AuthorityError
from app.services.identity_service import IdentityService
from mcp.server.fastmcp.exceptions import ToolError
from mcp.server.transport_security import TransportSecuritySettings
from mcp.types import ToolAnnotations
from pydantic import Field, ValidationError as PydanticValidationError, WithJsonSchema
from starlette.responses import PlainTextResponse
from starlette.routing import Route
from starlette.types import ASGIApp, Receive, Scope, Send

from app import mcp_agent_tools
from app.agent_key_file import AgentKeyFileError, read_agent_key_file
from app.config import get_settings
from app.project_access import EXPLAINED_STATUSES, db_project_access_notice
from app.database import async_session_maker, close_database, init_db
from app.maintenance import MaintenanceModeError, enforce_mcp_access
from app.models.agent import AgentActor
from app.schemas.agent import AgentPipelinePage, AgentPipelinePageQuery
from app.services.agent_service import (
    AgentConflictError,
    AgentPermissionError,
    AgentService,
    actor_has_scope,
    require_scope,
)
from app.services.agent_model_catalog_service import AgentModelConflictError
from app.services.model_card_service import CARD_READ_SCOPES, ModelCardRefusedError
from app.services.supplier_quota_service import QUOTA_REPORT_SCOPES, SupplierQuotaError, require_quota_report_scope
from app.services.agent_routing_service import AgentRoutingConflictError
from app.services.agent_team_setup_service import AgentTeamSetupConflictError
from app.services.task_service import TaskVersionConflictError
from app.mutation_versions import MissingMutationRevision
from app.services.triage_service import TriageConflictError
from app.utils.source_link_policy import SourceLinkRefused


MCP_AGENT_API_KEY_ENV = "MCP_AGENT_API_KEY"
MCP_AGENT_API_KEY_FILE_ENV = "MCP_AGENT_API_KEY_FILE"
# Set once by stdio startup from MCP_AGENT_API_KEY_FILE; never used by HTTP MCP startup.
_stdio_file_agent_key: Optional[str] = None
_http_agent_key: ContextVar[Optional[str]] = ContextVar("mcp_http_agent_key", default=None)
_session_factory: Callable[[], Any] = async_session_maker


class MCPAuthError(PermissionError):
    """Raised when MCP agent authentication fails."""


def _mcp_transport_security_settings() -> TransportSecuritySettings:
    """Build the explicit Host/Origin allowlist shared by mounted and standalone MCP."""
    settings = get_settings()
    return TransportSecuritySettings(
        enable_dns_rebinding_protection=settings.mcp_dns_rebinding_protection,
        allowed_hosts=settings.mcp_allowed_hosts,
        allowed_origins=settings.mcp_allowed_origins,
    )


def _allowed_transport_value(value: str, allowed_values: list[str]) -> bool:
    if value in allowed_values:
        return True
    return any(
        allowed.endswith(":*") and value.startswith(f"{allowed[:-2]}:")
        for allowed in allowed_values
    )


class MCPHostValidationMiddleware:
    """Reject untrusted MCP Host/Origin values before database authentication."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        security = _mcp_transport_security_settings()
        if not security.enable_dns_rebinding_protection:
            await self.app(scope, receive, send)
            return
        headers = {
            key.decode("latin1").lower(): value.decode("latin1")
            for key, value in scope.get("headers", [])
        }
        host = headers.get("host", "")
        if not _allowed_transport_value(host, security.allowed_hosts):
            await PlainTextResponse("Invalid Host header", status_code=421)(
                scope, receive, send
            )
            return
        origin = headers.get("origin")
        if origin and not _allowed_transport_value(
            origin, security.allowed_origins
        ):
            await PlainTextResponse("Invalid Origin header", status_code=403)(
                scope, receive, send
            )
            return
        await self.app(scope, receive, send)


class MCPAgentKeyMiddleware:
    """Extract and validate MCP HTTP agent credentials before protocol handling."""

    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        agent_key = _agent_key_from_scope(scope)
        if not agent_key:
            await PlainTextResponse("Missing MCP agent API key", status_code=401)(scope, receive, send)
            return

        try:
            async with _open_db_session() as db:
                await _authenticate_agent_key(db, agent_key)
                from starlette.requests import Request
                from app.http_authority import resolve_http_identity
                normalized = dict(scope)
                headers = list(scope.get("headers", []))
                bearer = next((value.decode() for name, value in headers if name.lower() == b"authorization"), None)
                if bearer:
                    scheme, _, supplied = bearer.partition(" ")
                    if scheme.lower() != "bearer" or supplied != agent_key:
                        raise MCPAuthError("Conflicting MCP credentials")
                    if any(name.lower() == b"x-agent-api-key" and value.decode("latin1") != agent_key for name, value in headers):
                        raise MCPAuthError("Conflicting MCP credentials")
                    headers = [(name, value) for name, value in headers if name.lower() != b"authorization"]
                    if not any(name.lower() == b"x-agent-api-key" for name, _ in headers):
                        headers.append((b"x-agent-api-key", agent_key.encode()))
                normalized["headers"] = headers
                # The tool handles any needed provisioning. Authentication alone must be a read.
                identity = await resolve_http_identity(Request(normalized), db, observe=False)
                if identity is None or identity.kind != "agent":
                    raise MCPAuthError("MCP requires one unambiguous agent identity")
        except (MCPAuthError, AuthorityError) as exc:
            await PlainTextResponse(str(exc), status_code=401)(scope, receive, send)
            return

        token = _http_agent_key.set(agent_key)
        try:
            await self.app(scope, receive, send)
        finally:
            _http_agent_key.reset(token)


class MCPExactPathAlias:
    """Route exact MCP mount path requests into the Streamable HTTP root app."""

    def __init__(self, app: ASGIApp, mount_path: str):
        self.app = app
        self.mount_path = mount_path.rstrip("/")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        rewritten = dict(scope)
        root_path = rewritten.get("root_path", "")
        rewritten["root_path"] = f"{root_path}{self.mount_path}"
        rewritten["path"] = "/"
        rewritten["raw_path"] = b"/"
        await self.app(rewritten, receive, send)


def set_mcp_session_factory(factory: Callable[[], Any]) -> None:
    """Override the DB session factory for tests."""
    global _session_factory
    _session_factory = factory


def reset_mcp_session_factory() -> None:
    """Restore the production DB session factory."""
    set_mcp_session_factory(async_session_maker)


@asynccontextmanager
async def _open_db_session() -> AsyncIterator[Any]:
    """Open a DB session from either production async factory or test override."""
    session_context = _session_factory()
    if hasattr(session_context, "__aenter__"):
        async with session_context as db:
            yield db
        return
    yield session_context


def _agent_key_from_scope(scope: Scope) -> Optional[str]:
    """Extract agent API key from HTTP MCP headers."""
    headers = {key.decode("latin1").lower(): value.decode("latin1") for key, value in scope.get("headers", [])}
    authorization = headers.get("authorization")
    if authorization and authorization.lower().startswith("bearer "):
        return authorization[7:].strip() or None
    return headers.get("x-agent-api-key")


def _current_agent_key() -> Optional[str]:
    """Return the HTTP or stdio MCP agent key."""
    return _http_agent_key.get() or os.getenv(MCP_AGENT_API_KEY_ENV) or _stdio_file_agent_key


def _load_stdio_agent_key() -> bool:
    """Prepare the stdio key from the environment or the configured key file.

    The variable wins when both are set. The file is read once at startup, so a
    rotated key takes effect on the next start.
    """
    global _stdio_file_agent_key
    if os.getenv(MCP_AGENT_API_KEY_ENV):
        return True
    key_file = os.getenv(MCP_AGENT_API_KEY_FILE_ENV)
    if not key_file:
        return False
    _stdio_file_agent_key = read_agent_key_file(key_file)
    return True


async def _authenticate_agent_key(db: Any, api_key: str) -> AgentActor:
    """Authenticate a real agent actor and reject bootstrap execution."""
    settings = get_settings()
    if settings.agent_bootstrap_api_key and api_key == settings.agent_bootstrap_api_key:
        raise MCPAuthError("Bootstrap agent key cannot be used for MCP execution")

    actor = await AgentService(db).authenticate(api_key, touch=False)
    if not actor:
        raise MCPAuthError("Invalid or disabled MCP agent API key")
    if actor.name == "bootstrap-agent":
        raise MCPAuthError("Bootstrap agent actor cannot be used for MCP execution")
    return actor


ScopeRequirement = Optional[str | tuple[str, ...]]
ROUTING_READ_SCOPE_REQUIREMENT: tuple[str, ...] = (
    "planning:read",
    "planning:write",
    "assignments:read",
    "assignments:write",
)

# Every tool declares one of these. MCP clients treat a tool that declares
# nothing as destructive and open-world, and a client running without a person
# to approve calls then refuses it. All tools act only on WorkChord's own
# records, so none is open-world.
TRIAGE_CREATE_PAYLOAD_SCHEMA: dict[str, Any] = {
    "type": "object",
    "description": (
        "Triage item. project_hint_id, labels, priority_hint and source are required; a create "
        "without them is refused with the valid projects and labels. assignee_hint and "
        "iteration_hint_id are optional but should be provided when known."
    ),
    "required": ["title", "project_hint_id", "labels", "priority_hint", "source"],
    "properties": {
        "title": {"type": "string", "minLength": 1, "maxLength": 500},
        "description": {"type": ["string", "null"]},
        "source": {"type": "string", "maxLength": 100, "description": "Which run or review produced the item."},
        "source_url": {"type": ["string", "null"], "maxLength": 1000},
        "external_key": {"type": ["string", "null"], "maxLength": 255},
        "project_hint_id": {"type": "integer", "description": "Project the item belongs to."},
        "labels": {"type": "array", "items": {"type": "string"}, "minItems": 1},
        "priority_hint": {"type": "integer", "minimum": 1, "maximum": 10},
        "assignee_hint": {"type": ["string", "null"], "maxLength": 255, "description": "Optional; provide when known."},
        "iteration_hint_id": {"type": ["integer", "null"], "description": "Optional; provide when known."},
        "metadata_json": {"type": "object"},
    },
    "additionalProperties": True,
}

QUOTA_READ_SCOPES = ("planning:read", "team:read", "admin")
READ_ONLY_TOOL = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
# Creates or changes records; the change is attributed and nothing is removed.
WRITE_TOOL = ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False)
# Removes a record.
REMOVAL_TOOL = ToolAnnotations(readOnlyHint=False, destructiveHint=True, openWorldHint=False)


def _skill_bundle_scope_requirement() -> ScopeRequirement:
    """Match MCP skill delivery to the configured REST public/private mode."""
    return None if get_settings().agent_skill_bundles_public else "skills:read"


def _require_scope_requirement(actor: AgentActor, required: ScopeRequirement) -> None:
    """Require one scope or any scope from an explicit alternative set."""
    if required is None:
        return
    if isinstance(required, str):
        require_scope(actor, required)
        return
    if required is QUOTA_REPORT_SCOPES:
        # The same refusal, code and next step as the REST measurement route.
        require_quota_report_scope(actor)
        return
    if not any(actor_has_scope(actor, scope) for scope in required):
        raise AgentPermissionError(
            f"Missing required scope; expected one of: {', '.join(required)}"
        )


@asynccontextmanager
async def _agent_context(required_scope: ScopeRequirement = None, *, preview=False, observe=True) -> AsyncIterator[tuple[Any, AgentActor]]:
    """Open an authenticated MCP agent DB context."""
    api_key = _current_agent_key()
    if not api_key:
        raise MCPAuthError(f"Missing {MCP_AGENT_API_KEY_ENV} or HTTP agent key")
    async with _open_db_session() as db:
        async with command_transaction(db, mode="preview" if preview else "apply"):
            actor = await _authenticate_agent_key(db, api_key)
            _require_scope_requirement(actor, required_scope)
            from app.maintenance import scope_requirement_is_mutating
            from app.services.pm_harness_service import observe_pm_harness
            from app.services.pm_ownership_service import begin_pm_command

            authority = await IdentityService(db).actor_context(actor, source="mcp", provision=observe)
            if not preview and scope_requirement_is_mutating(required_scope):
                authority = await begin_pm_command(db, authority, api_key)
                _require_scope_requirement(actor, required_scope)
            db.info["authority"] = authority
            if observe:
                await observe_pm_harness(db)
            yield db, actor


def _reads_as_missing(exc: Exception) -> bool:
    if isinstance(exc, AuthorityError):
        return exc.status in EXPLAINED_STATUSES
    return isinstance(exc, LookupError)


def _validation_error_entry(error: Mapping[str, Any]) -> dict[str, Any]:
    """One refused field: the type, location and reason text REST gives, and nothing else."""
    return {
        "type": error.get("type", "value_error"),
        "loc": list(error.get("loc", ())),
        "msg": error.get("msg", "Request validation failed"),
    }


def _structured_tool_error(exc: Exception, *, access_notice: dict[str, Any] | None = None) -> str:
    """Return stable, machine-readable conflict and validation errors.

    ``access_notice`` explains a refusal that reads as missing or denied to an agent
    whose principal holds no project role, as a REST 403 or 404 does: an authority
    refusal with one of those statuses or a lookup error (a ``NotFoundError`` is one:
    tools report a project resource the agent cannot read that way). The type decides,
    never the message. Every other error keeps its envelope.
    """
    from app.commands import AggregateVersionConflict, HierarchyScopeError
    explained = access_notice is not None and _reads_as_missing(exc)
    if isinstance(exc, (AuthorityError, AggregateVersionConflict, HierarchyScopeError, MissingMutationRevision, PlanningConflict, ReviewRefused)):
        detail = exc.detail()
        return json.dumps({**detail, "access_notice": access_notice} if explained else detail, ensure_ascii=False, sort_keys=True)
    if isinstance(exc, AgentRoutingConflictError):
        payload = exc.detail()
    elif isinstance(exc, AgentTeamSetupConflictError):
        payload = exc.detail()
    elif isinstance(exc, AgentModelConflictError | SupplierQuotaError):
        payload = exc.detail()
    elif isinstance(exc, ModelCardRefusedError):
        payload = {"code": "model_card_refused", "message": str(exc), "errors": exc.detail()}
    elif isinstance(exc, TaskVersionConflictError):
        payload = exc.detail()
    elif isinstance(exc, AgentConflictError):
        payload = {"code": "agent_state_conflict", "message": str(exc)}
    elif isinstance(exc, TriageConflictError):
        payload = {"code": "triage_state_conflict", "message": str(exc)}
    elif isinstance(exc, SourceLinkRefused):
        payload = exc.detail()
    elif isinstance(exc, AgentPermissionError):
        payload = {"code": "agent_permission_denied", "message": str(exc)}
    elif isinstance(exc, MCPAuthError):
        payload = {"code": "agent_authentication_failed", "message": str(exc)}
    elif isinstance(exc, MaintenanceModeError):
        payload = exc.detail()
    elif isinstance(exc, LookupError):
        payload = {"code": "agent_resource_not_found", "message": str(exc)}
    elif isinstance(exc, PydanticValidationError):
        payload = {
            "code": "agent_validation_error",
            "message": "Request validation failed",
            "errors": [_validation_error_entry(error) for error in exc.errors(include_url=False)],
        }
    else:
        payload = {"code": "agent_validation_error", "message": str(exc)}
    if explained:
        payload = {**payload, "access_notice": access_notice}
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str)


@asynccontextmanager
async def _admin_read_context(*routes: str) -> AsyncIterator[tuple[Any, AgentActor]]:
    """Open the context of an admin:read read: the agent's own key, read-only, audited per route.

    It mirrors what the REST transport does for the listed admin reads: the
    authority is marked admin_read, the read services see the transient admin
    reader (never the stored actor), and one admin_read audit row names each
    route template read. Callers pass the result through the same redaction.
    """
    from dataclasses import replace
    from app.admin_read import ADMIN_READ_SCOPE, record_admin_read
    from app.routers.agent import admin_reader_actor
    from app.services.agent_service import actor_scopes
    api_key = _current_agent_key()
    if not api_key:
        raise MCPAuthError(f"Missing {MCP_AGENT_API_KEY_ENV} or HTTP agent key")
    async with _open_db_session() as db:
        async with command_transaction(db, mode="apply"):
            actor = await _authenticate_agent_key(db, api_key)
            scopes = actor_scopes(actor)
            if ADMIN_READ_SCOPE not in scopes:
                raise AgentPermissionError(f"Missing required scope: {ADMIN_READ_SCOPE}")
            authority = await IdentityService(db).actor_context(actor, source="mcp")
            authority = replace(authority, admin_read=True, read_only=True)
            db.info["authority"] = authority
            for route in routes:
                await record_admin_read(db, authority, route)
            yield db, admin_reader_actor(actor)


async def _admin_read_call(routes: tuple[str, ...], func: Callable[[Any, AgentActor], Any]) -> Any:
    """Run an admin:read tool with the same error mapping as every service-backed tool."""
    try:
        enforce_mcp_access(None)
        async with _admin_read_context(*routes) as (db, reader):
            return await func(db, reader)
    except ToolError:
        raise
    except (AuthorityError, MCPAuthError, MaintenanceModeError, AgentRoutingConflictError, AgentTeamSetupConflictError,
            AgentModelConflictError, AgentConflictError, AgentPermissionError, ValueError, LookupError) as exc:
        raise ToolError(_structured_tool_error(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive redaction boundary
        raise ToolError("MCP tool failed") from exc


async def _tool_call(required_scope: ScopeRequirement, func: Callable[[Any, AgentActor], Any], *, preview=False, observe=True) -> Any:
    """Run a service-backed MCP tool and return MCP-safe errors."""
    access_notice = None
    try:
        enforce_mcp_access(required_scope)
        async with _agent_context(required_scope, preview=preview, observe=observe) as (db, actor):
            access_notice = db_project_access_notice(db)
            return await func(db, actor)
    except ToolError:
        raise
    except (
        MissingMutationRevision,
        AggregateVersionConflict,
        HierarchyScopeError,
        PlanningConflict,
        AuthorityError,
        MCPAuthError,
        MaintenanceModeError,
        AgentRoutingConflictError,
        AgentTeamSetupConflictError,
        AgentModelConflictError,
        SupplierQuotaError,
        ModelCardRefusedError,
        AgentConflictError,
        AgentPermissionError,
        TriageConflictError,
        TaskVersionConflictError,
        ValueError,
        LookupError,
    ) as exc:
        raise ToolError(_structured_tool_error(exc, access_notice=access_notice)) from exc
    except Exception as exc:  # pragma: no cover - defensive redaction boundary
        raise ToolError("MCP tool failed") from exc


async def _json_resource(required_scope: ScopeRequirement, func: Callable[[Any, AgentActor], Any]) -> str:
    """Return a JSON resource payload through the authenticated MCP context."""
    value = await _tool_call(required_scope, func)
    return json.dumps(value, ensure_ascii=False, default=str)


async def _skill_bundle_prompt(value: str) -> str:
    """Authenticate and authorize one role prompt under bundle delivery policy."""
    async with _agent_context(_skill_bundle_scope_requirement()):
        return value


def create_mcp_server() -> FastMCP:
    """Create the WorkChord FastMCP server."""
    settings = get_settings()
    mcp = FastMCP(
        "WorkChord",
        instructions=(
            "Use these tools to inspect and execute WorkChord work. "
            "Stable workers first read capabilities and agent_get_my_work, then use "
            "agent_begin_my_work for the exact server-selected assignment. Include "
            "idempotency keys for every mutation. Legacy claim tools are supervised "
            "compatibility operations, not the assigned-work lifecycle."
        ),
        stateless_http=True,
        json_response=True,
        host=settings.mcp_http_host,
        streamable_http_path="/",
        transport_security=_mcp_transport_security_settings(),
    )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_capabilities() -> dict[str, Any]:
        """Return authenticated actor identity, features, limits, and compatible skills."""
        return await _tool_call(
            None,
            lambda db, actor: mcp_agent_tools.get_agent_capabilities(db, actor),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_team_topology() -> dict[str, Any]:
        """Return the bound team's members, roles, model binding keys and runtime references."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.get_agent_team_topology(
                db,
                actor,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_team_setup_status() -> dict[str, Any]:
        """Return desired, configured, and runtime readiness for the bound team."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.get_agent_team_setup_status(
                db,
                actor,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_actor_roster(
        include_disabled: bool = False,
    ) -> list[dict[str, Any]]:
        """List enabled, secret-free actor dispatch metadata for PM routing."""
        return await _tool_call(
            ("assignments:read", "assignments:write", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_agent_actor_roster(
                db,
                actor,
                include_disabled=include_disabled,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_report_supplier_quota(payload: dict[str, Any]) -> dict[str, Any]:
        """Report what the harness usage display shows: weekly windows (key, used_percent, resets_at),
        observed_at, optional harness, and session_limited_until when a 5-hour session limit stopped you.
        For supplier_account_not_set, ask a workspace operator to assign the account in Team → Quotas."""
        return await _tool_call(
            QUOTA_REPORT_SCOPES,
            lambda db, actor: mcp_agent_tools.report_supplier_quota(db, actor, payload),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_supplier_quota(account_id: Annotated[int | None, Field(gt=0)] = None) -> dict[str, Any] | list[dict[str, Any]]:
        """Read supplier accounts with their quota windows (used, remaining, reset time, source, age)."""
        return await _tool_call(
            QUOTA_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_supplier_quota(db, actor, account_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_directory_actors(
        offset: Annotated[int, Field(ge=0)] = 0, limit: Annotated[int, Field(ge=1, le=100)] = 100,
        q: Annotated[str | None, Field(max_length=255)] = None, team_id: Annotated[int | None, Field(gt=0)] = None,
    ) -> dict[str, Any]:
        """Look up existing directory actors within the caller's visibility."""
        from app.services.operating_teams import actor_directory

        async def read_directory(db, actor):
            result = await actor_directory(db, offset=offset, limit=limit, q=q, team_id=team_id)
            return result.model_dump(mode="json")

        return await _tool_call(("planning:read", "team:read"), read_directory)

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_project_team(project_id: Annotated[int, Field(gt=0)]) -> dict[str, Any]:
        """Read a project's effective team, source, revision and visible members."""
        from app.services.operating_teams import actor_directory, resolve_project_team
        from app.authority import require_project

        async def read_team(db, actor):
            require_project(db, project_id)
            team = await resolve_project_team(db, project_id)
            page = await actor_directory(db, team_id=team.team_id) if team.team_id else None
            return {"team_id": team.team_id, "source": team.source, "revision": team.revision,
                    "required": team.required, "directory": page.model_dump(mode="json") if page else None}

        return await _tool_call(("planning:read", "team:read"), read_team)

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_model_options(task_id: Annotated[int, Field(gt=0)],
                                           after_binding_id: Annotated[int, Field(ge=0)] = 0) -> dict[str, Any]:
        """Read versioned choices for a task with no planned execution model."""
        from app.services.task_model_choice import TaskModelChoiceService

        async def read_choices(db, actor):
            return (await TaskModelChoiceService(db).options(task_id, after_binding_id=after_binding_id)).model_dump(mode="json")

        return await _tool_call("planning:read", read_choices)

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_set_task_model(task_id: Annotated[int, Field(gt=0)], payload: dict[str, Any]) -> dict[str, Any]:
        """Save the reviewed actor, assignee and model for an unassigned task without dispatching."""
        from app.services.task_model_choice import TaskModelChoiceService
        from app.schemas.task_model_choice import SetTaskModel

        async def choose(db, actor):
            choice = SetTaskModel.model_validate(payload)
            return (await TaskModelChoiceService(db).save(task_id, choice)).model_dump(mode="json")

        return await _tool_call("planning:write", choose)

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_model_capacity(
        account_id: Annotated[int | None, Field(gt=0)] = None,
        catalog_key: Annotated[str | None, Field(min_length=1, max_length=120)] = None,
        actor_id: Annotated[int | None, Field(gt=0)] = None,
    ) -> dict[str, Any]:
        """Read what each model and agent can still take, with the inputs of the calculation.

        An agent without a planning or team scope reads only its own capacity (leave the filters empty)."""
        return await _tool_call(
            None,
            lambda db, actor: mcp_agent_tools.get_model_capacity(
                db, actor, account_id=account_id, catalog_key=catalog_key, actor_id=actor_id
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_model_cards(
        provider: Annotated[str | None, Field(max_length=120)] = None,
        domain: Annotated[str | None, Field(max_length=80)] = None,
        modality: Annotated[str | None, Field(max_length=120)] = None,
        max_input_price: Annotated[Decimal | None, Field(ge=0, max_digits=24, decimal_places=12)] = None,
        max_output_price: Annotated[Decimal | None, Field(ge=0, max_digits=24, decimal_places=12)] = None,
        catalog_key: Annotated[str | None, Field(max_length=120)] = None,
        include_retired: bool = False,
    ) -> list[dict[str, Any]]:
        """List model cards (capability, list price, speed); every filter given must match."""
        return await _tool_call(
            CARD_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.list_model_cards(
                db,
                actor,
                provider=provider,
                domain=domain,
                modality=modality,
                max_input_price=max_input_price,
                max_output_price=max_output_price,
                catalog_key=catalog_key,
                include_retired=include_retired,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_model_card(card_key: str) -> dict[str, Any]:
        """Read one model card by key, retired or not."""
        return await _tool_call(
            CARD_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_model_card(db, actor, card_key),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_model_card(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Add a model card at revision 1 (needs the catalog:write scope)."""
        return await _tool_call(
            "catalog:write",
            lambda db, actor: mcp_agent_tools.create_model_card(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_model_catalog(
        include_disabled: bool = False,
    ) -> list[dict[str, Any]]:
        """List provider-neutral model capability declarations."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.list_agent_model_catalog(
                db,
                actor,
                include_disabled=include_disabled,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_model_catalog_entry(
        catalog_key: str,
    ) -> dict[str, Any]:
        """Read one model capability declaration by stable key."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.get_agent_model_catalog_entry(
                db,
                actor,
                catalog_key,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_model_bindings(
        actor_id: int | None = None,
        include_disabled: bool = False,
    ) -> list[dict[str, Any]]:
        """List secret-free actor model bindings."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.list_agent_model_bindings(
                db,
                actor,
                actor_id=actor_id,
                include_disabled=include_disabled,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_model_binding(binding_id: int) -> dict[str, Any]:
        """Read one active or historical actor model binding."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.get_agent_model_binding(
                db,
                actor,
                binding_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_routing_assessment(
        task_id: int,
    ) -> dict[str, Any]:
        """Read the current task-version-bound routing assessment."""
        return await _tool_call(
            ROUTING_READ_SCOPE_REQUIREMENT,
            lambda db, actor: mcp_agent_tools.get_task_routing_assessment(
                db,
                actor,
                task_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_task_routing_assessments(
        task_id: int,
        limit: int = 100,
    ) -> dict[str, Any]:
        """List bounded append-only routing-assessment history newest first."""
        return await _tool_call(
            ROUTING_READ_SCOPE_REQUIREMENT,
            lambda db, actor: mcp_agent_tools.list_task_routing_assessments(
                db,
                actor,
                task_id,
                limit=limit,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_task_routing_assessment(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Append an audited assessment for the current task version."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_task_routing_assessment(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_reviewer_feasibility(
        task_id: int,
        expected_task_version: int,
        executor_actor_id: int,
        executor_binding_id: int,
        reviewer_profile_id: int,
        reviewer_binding_id: int,
        assessment_id: int | None = None,
    ) -> dict[str, Any]:
        """Check one reviewer's feasibility before execution or recovery without assigning work."""
        return await _tool_call(
            "planning:read",
            lambda db, actor: mcp_agent_tools.get_reviewer_feasibility(
                db, actor, task_id,
                expected_task_version=expected_task_version,
                executor_actor_id=executor_actor_id,
                executor_binding_id=executor_binding_id,
                reviewer_profile_id=reviewer_profile_id,
                reviewer_binding_id=reviewer_binding_id,
                assessment_id=assessment_id,
            ),
            observe=False,
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_task_routing(
        task_id: int,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Preview candidates without mutating task or assignment state."""
        return await _tool_call(
            ROUTING_READ_SCOPE_REQUIREMENT,
            lambda db, actor: mcp_agent_tools.preview_task_routing(
                db,
                actor,
                task_id,
                payload,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_reconcile_planning_window(
        task_id: int, planning_receipt_id: int | None = None, planning_actor_id: int | None = None,
        planning_command_key: str | None = None, apply: bool = False, expected_evidence_digest: str | None = None,
        idempotency_key: str | None = None, rationale: str | None = None, correlation_id: str | None = None,
    ) -> Any:
        """Inspect or reconcile one historical iteration cutoff as an authenticated operator."""
        from app.services.planning_window_reconciliation import reconcile_window
        return await _tool_call("admin:write", lambda db, actor: reconcile_window(db, actor, task_id, planning_receipt_id,
            planning_actor_id=planning_actor_id,planning_command_key=planning_command_key,
            apply=apply, expected_evidence_digest=expected_evidence_digest, idempotency_key=idempotency_key,
            rationale=rationale, correlation_id=correlation_id))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_attest_review_evidence(
        task_id: int, payload: dict[str, Any], idempotency_key: str, rationale: str, correlation_id: str
    ) -> Any:
        """Issue or revoke review evidence for one submitted candidate as the authenticated operator."""
        from app.services.review_evidence import record_review_evidence
        return await _tool_call("admin:write",lambda db, actor: record_review_evidence(db,actor,task_id,payload,
            idempotency_key=idempotency_key,rationale=rationale,correlation_id=correlation_id))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_reconcile_run_provenance(
        run_id: int, apply: bool = False, expected_evidence_digest: str | None = None,
        archived_acknowledgement: dict[str, Any] | None = None, idempotency_key: str | None = None,
        rationale: str | None = None, correlation_id: str | None = None,
    ) -> Any:
        """Inspect or apply bounded run evidence as an authenticated workspace operator."""
        from app.services.execution_reconciliation import reconcile_execution_request
        return await _tool_call("admin:write", lambda db, actor: reconcile_execution_request(
            db, actor, run_id, apply=apply, expected_evidence_digest=expected_evidence_digest,
            archived_acknowledgement=archived_acknowledgement, idempotency_key=idempotency_key,
            rationale=rationale, correlation_id=correlation_id), preview=not apply)

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_model_catalog_entry(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create a provider-neutral model declaration as an admin actor."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.create_agent_model_catalog_entry(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_model_catalog_entry(
        catalog_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update one model declaration behind an optimistic revision."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.update_agent_model_catalog_entry(
                db,
                actor,
                catalog_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_disable_model_catalog_entry(
        catalog_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Soft-disable one model declaration after reconciliation."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.disable_agent_model_catalog_entry(
                db,
                actor,
                catalog_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_model_binding(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create one actor model binding as an admin actor."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.create_agent_model_binding(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_model_binding(
        binding_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update one actor model binding behind an optimistic revision."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.update_agent_model_binding(
                db,
                actor,
                binding_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_disable_model_binding(
        binding_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Soft-disable one actor model binding after reconciliation."""
        return await _tool_call(
            "admin:write",
            lambda db, actor: mcp_agent_tools.disable_agent_model_binding(
                db,
                actor,
                binding_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_assignment(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Dispatch one task to an exact actor using the durable assignment contract."""
        return await _tool_call(
            "assignments:write",
            lambda db, actor: mcp_agent_tools.create_agent_assignment(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_assignments(
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
    ) -> list[dict[str, Any]]:
        """List durable task assignments for PM restart/reconciliation."""
        return await _tool_call(
            ("assignments:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_agent_assignments(
                db,
                actor,
                task_id=task_id,
                actor_id=actor_id,
                purpose=purpose,
                state=state,
                limit=limit,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_assignments_page(
        task_id: Optional[int] = None,
        actor_id: Optional[int] = None,
        purpose: Optional[str] = None,
        state: Optional[str] = None,
        limit: int = 200,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """Read all durable assignments page by page, ordered by assignment id (not queue order).

        Pass next_cursor back as cursor until has_more is false; every row present for
        the whole read is returned exactly once. limit must be 1 to 500.
        """
        return await _tool_call(
            ("assignments:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_agent_assignments_page(
                db,
                actor,
                task_id=task_id,
                actor_id=actor_id,
                purpose=purpose,
                state=state,
                limit=limit,
                cursor=cursor,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_assignment(
        assignment_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Reassign, reorder, defer, or cancel a queued durable assignment."""
        return await _tool_call(
            "assignments:write",
            lambda db, actor: mcp_agent_tools.update_agent_assignment(
                db,
                actor,
                assignment_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_my_work(
        limit: int = 20,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """Return the server-authoritative resume, begin, wait, or recovery decision."""
        return await _tool_call(
            ("assignments:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_my_work(
                db,
                actor,
                limit=limit,
                cursor=cursor,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_my_claims() -> list[dict[str, Any]]:
        """List claims currently owned by the authenticated actor."""
        return await _tool_call(
            ("assignments:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.list_my_claims(db, actor),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_my_runs(limit: int = 50) -> list[dict[str, Any]]:
        """List recent runs owned by the authenticated actor."""
        return await _tool_call(
            ("assignments:read", "runs:write"),
            lambda db, actor: mcp_agent_tools.list_my_runs(
                db,
                actor,
                limit=limit,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_complete_task_context(
        task_id: int,
        assignment_id: Optional[int] = None,
    ) -> dict[str, Any]:
        """Return assignment-bound brief, dependency states, readiness, and timeline."""
        return await _tool_call(
            ("assignments:read", "tasks:read", "verification:read"),
            lambda db, actor: mcp_agent_tools.get_complete_task_context(
                db,
                actor,
                task_id,
                assignment_id=assignment_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_begin_my_work(
        payload: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Atomically accept, fence, claim, run, and activate selected work."""
        return await _tool_call(
            "work:execute",
            lambda db, actor: mcp_agent_tools.begin_my_work(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_renew_my_work(
        payload: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Atomically renew the current assignment fence and run heartbeat."""
        return await _tool_call(
            "work:execute",
            lambda db, actor: mcp_agent_tools.renew_my_work(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_report_discovery(
        payload: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Report claim-bound out-of-scope work to PM-controlled Triage."""
        return await _tool_call(
            "triage:write",
            lambda db, actor: mcp_agent_tools.report_discovery(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_submit_my_work(
        payload: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Atomically submit evidence, resolve, fulfill, and release selected work."""
        return await _tool_call(
            "work:execute",
            lambda db, actor: mcp_agent_tools.submit_my_work(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_fail_my_work(
        payload: dict[str, Any],
        idempotency_key: str,
    ) -> dict[str, Any]:
        """Atomically fail or cancel work and leave a typed recovery signal."""
        return await _tool_call(
            "work:execute",
            lambda db, actor: mcp_agent_tools.fail_my_work(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_my_reviews(
        limit: int = 50,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """Return this actor's separate verification assignment queue."""
        return await _tool_call(
            ("verification:read", "verification:write"),
            lambda db, actor: mcp_agent_tools.get_my_reviews(
                db,
                actor,
                limit=limit,
                cursor=cursor,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_declare_review_harness_session(
        assignment_id: int,
        kind: str,
        session_id: str,
    ) -> dict[str, Any]:
        """Declare the runtime-supplied {kind, session_id} this verifier reviews in, before its verdict.

        Repeating a pair changes nothing; a resumed review declares its new session after the first.
        """
        return await _tool_call(
            "verification:write",
            lambda db, actor: mcp_agent_tools.declare_review_harness_session(
                db,
                actor,
                assignment_id,
                {"kind": kind, "session_id": session_id},
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_submit_review_verdict(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Record an independent pass/reject verdict and optional rework handoff."""
        return await _tool_call(
            "verification:write",
            lambda db, actor: mcp_agent_tools.submit_review_verdict(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_merge_approval(assignment_id: int) -> dict[str, Any]:
        """Read this reviewer's latest non-closing approval for a review assignment and whether it can close the task."""
        return await _tool_call(
            ("verification:read", "verification:write"),
            lambda db, actor: mcp_agent_tools.get_merge_approval(db, actor, assignment_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_close_review_after_merge(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Close the task from this reviewer's pending approval once its delivery merge is verified."""
        return await _tool_call(
            "verification:write",
            lambda db, actor: mcp_agent_tools.close_review_after_merge(
                db, actor, payload, idempotency_key=idempotency_key, rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_attest_retained_planning_output(run_id: int, payload: dict[str, Any], idempotency_key: str) -> Any:
        """Record the original worker's present attribution of its retained, previously checkpointed output."""
        from app.schemas.agent import AgentRetainedOutputAttestation
        from app.services.retained_planning_output import attest_retained_output
        return await _tool_call("work:execute", lambda db, actor: attest_retained_output(db,actor,run_id,
            AgentRetainedOutputAttestation.model_validate(payload),idempotency_key=idempotency_key))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_recovery_tasks(
        limit: int = 50,
        cursor: Optional[str] = None,
    ) -> dict[str, Any]:
        """List active tasks with no valid live execution owner."""
        return await _tool_call(
            "recovery:read",
            lambda db, actor: mcp_agent_tools.list_agent_recovery_tasks(
                db,
                actor,
                limit=limit,
                cursor=cursor,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_requeue_recovery(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Reconcile stale ownership and dispatch one ordered recovery assignment."""
        return await _tool_call(
            "recovery:write",
            lambda db, actor: mcp_agent_tools.requeue_agent_recovery(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_estimate_retained_work(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Review remaining delivery effort against an exact released run."""
        return await _tool_call(
            "recovery:write",
            lambda db, actor: mcp_agent_tools.estimate_agent_retained_work(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_release_recovery(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """End stale ownership under the recovery fence and leave the task active and unowned."""
        return await _tool_call(
            "recovery:write",
            lambda db, actor: mcp_agent_tools.release_agent_recovery(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_drain_actor(
        actor_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Cancel one team actor's queued assignments and release its stale runs, fenced by its queue revision."""
        return await _tool_call(
            "recovery:write",
            lambda db, actor: mcp_agent_tools.drain_agent_actor(
                db,
                actor,
                actor_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_pipeline() -> dict[str, list[dict[str, Any]]]:
        """Return the whole Pipeline for up to 500 tasks. Use agent_get_pipeline_page for paging."""
        return await _tool_call(
            "planning:read",
            lambda db, actor: mcp_agent_tools.get_agent_pipeline(db, actor),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_pipeline_page(query: AgentPipelinePageQuery | None = None) -> AgentPipelinePage:
        """Read one stage page and counts for all stages in the same scope.

        Continue with the returned stage and next_cursor as query.stage and
        query.cursor, keeping the scope and filters the same.
        """
        return await _tool_call(
            "planning:read",
            lambda db, _actor: mcp_agent_tools.get_agent_pipeline_page(db, query),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_run_detail(run_id: int) -> dict[str, Any] | None:
        """Return one agent run with its chronological events."""
        return await _tool_call(
            "planning:read",
            lambda db, actor: mcp_agent_tools.get_agent_run_detail(
                db,
                actor,
                run_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_execution_usage(run_id: int) -> dict[str, Any] | None:
        """Read the current immutable usage report for an authorized attempt."""
        return await _tool_call(("tasks:read", "runs:write", "work:execute", "planning:read"),
            lambda db, actor: mcp_agent_tools.get_execution_usage(db, actor, run_id))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_record_execution_usage(run_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Append an idempotent attempt-total usage report or explicit correction."""
        return await _tool_call(("runs:write", "work:execute"),
            lambda db, actor: mcp_agent_tools.record_execution_usage(db, actor, run_id, payload))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_execution_usage_summary(project_id: Optional[int] = None, iteration_id: Optional[int] = None,
        lookback_days: int = 30, budget_amount: Optional[str] = None, budget_currency: Optional[str] = None) -> dict[str, Any]:
        """Read scoped reported usage, immutable price estimates and advisory coverage."""
        return await _tool_call(("tasks:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.get_execution_usage_summary(db, actor, project_id=project_id, iteration_id=iteration_id,
                lookback_days=lookback_days, budget_amount=budget_amount, budget_currency=budget_currency))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_ready_tasks(
        iteration_id: Optional[int] = None,
        tags: Optional[list[str]] = None,
        priority_min: Optional[int] = None,
        priority_max: Optional[int] = None,
        assignee_id: Optional[int] = None,
        capabilities: Optional[list[str]] = None,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """List claimable agent-ready tasks."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_ready_tasks(
                db,
                actor,
                iteration_id=iteration_id,
                tags=tags,
                priority_min=priority_min,
                priority_max=priority_max,
                assignee_id=assignee_id,
                capabilities=capabilities,
                limit=limit,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_convert_triage_to_backlog(triage_item_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        """Convert intake into unscheduled project work."""
        return await _tool_call("triage:write", lambda db, actor: mcp_agent_tools.convert_triage_to_backlog(db, actor, triage_item_id, payload))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_actions(task_id: int) -> dict[str, Any]:
        """Read shared allowed actions and typed blockers for the authenticated actor."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_task_actions(db, actor, task_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_detail(task_id: int, limit: int = 50) -> dict[str, Any] | None:
        """Read bounded UI context; use complete context for execution."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_task_detail(db, actor, task_id, limit))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_progress_history(task_id: int, limit: int = 10, after_id: int = 0) -> dict[str, Any]:
        """Read progress history with the REST cursor and page shape."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_task_progress_history(db, actor, task_id, limit, after_id))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_apply_task_command(task_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Apply an explicit domain command with version and reason."""
        return await _tool_call("tasks:write", lambda db, actor: mcp_agent_tools.apply_task_command(db, actor, task_id, payload))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_backlog_task(project_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Capture project backlog work without an iteration."""
        return await _tool_call("tasks:write", lambda db, actor: mcp_agent_tools.create_project_backlog_task(db, actor, project_id, payload))

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_write_task_brief(task_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Save canonical brief fields with a current task version."""
        return await _tool_call("tasks:write", lambda db, actor: mcp_agent_tools.write_task_brief(db, actor, task_id, payload))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_routing_check(
        task_id: int, assignee_id: Optional[int] = None, routing: Optional[dict[str, Any]] = None
    ) -> dict[str, Any]:
        """Check a brief's routing against an assignee and the review policy; offers a consistent routing.

        Pass routing (the structured routing of the brief) to preview a proposed one together with the
        assignee; the stored routing is checked without it. Nothing is written either way.
        """
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.check_task_routing(db, actor, task_id, assignee_id, routing),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_convert_task_routing(task_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Preview or apply moving a brief's free-text first rung, escalation and reviewer into structured routing."""
        return await _tool_call("tasks:write", lambda db, actor: mcp_agent_tools.convert_task_routing(db, actor, task_id, payload))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_context(task_id: int) -> dict[str, Any] | None:
        """Get task details plus merged timeline context."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_task_context(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_claim_task(
        task_id: int,
        lease_seconds: int = 3600,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Claim a task lease for this agent."""
        return await _tool_call(
            "tasks:write",
            lambda db, actor: mcp_agent_tools.claim_task(
                db,
                actor,
                task_id,
                lease_seconds=lease_seconds,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_renew_claim(
        task_id: int,
        lease_seconds: int = 3600,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Renew this agent's task lease."""
        return await _tool_call(
            "tasks:write",
            lambda db, actor: mcp_agent_tools.renew_task(
                db,
                actor,
                task_id,
                lease_seconds=lease_seconds,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_release_task(
        task_id: int,
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Release this agent's task lease."""
        return await _tool_call(
            "tasks:write",
            lambda db, actor: mcp_agent_tools.release_task(
                db,
                actor,
                task_id,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_task(
        iteration_id: int,
        payload: dict[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any]:
        """Compatibility task create; PM automation uses agent_create_planning_task."""
        return await _tool_call(
            ("planning:write", "tasks:write"),
            lambda db, actor: mcp_agent_tools.create_task(
                db,
                actor,
                iteration_id,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_patch_task(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Compatibility patch; PM automation uses agent_patch_planning_task."""
        return await _tool_call(
            ("planning:write", "tasks:write"),
            lambda db, actor: mcp_agent_tools.update_task(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_planning_task(
        iteration_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create a decomposed task through an exact audited PM command."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_planning_task(
                db,
                actor,
                iteration_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_patch_planning_task(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Patch decomposition fields through an exact audited PM command."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.patch_planning_task(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_append_task_event(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Append an agent-authored task event."""
        return await _tool_call(
            "events:write",
            lambda db, actor: mcp_agent_tools.append_task_event(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_start_run(
        payload: dict[str, Any],
        idempotency_key: Optional[str] = None,
    ) -> dict[str, Any]:
        """Start an agent run trace."""
        return await _tool_call(
            "runs:write",
            lambda db, actor: mcp_agent_tools.start_agent_run(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_append_run_event(run_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        """Append an event to an agent run."""
        return await _tool_call(
            "runs:write",
            lambda db, actor: mcp_agent_tools.append_run_event(db, actor, run_id, payload),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_declare_run_harness_session(
        run_id: int,
        kind: str,
        session_id: str,
    ) -> dict[str, Any]:
        """Declare the runtime-supplied {kind, session_id} this actor works in while its run is running.

        A run that began without one takes it as its first session. Repeating a
        pair changes nothing; a resumed worker declares its new session after the first.
        """
        return await _tool_call(
            "runs:write",
            lambda db, actor: mcp_agent_tools.declare_run_harness_session(
                db,
                actor,
                run_id,
                {"kind": kind, "session_id": session_id},
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_finish_run(run_id: int, payload: dict[str, Any]) -> dict[str, Any] | None:
        """Finish an agent run trace."""
        return await _tool_call(
            "runs:write",
            lambda db, actor: mcp_agent_tools.finish_agent_run(db, actor, run_id, payload),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_project(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create a project through the audited PM planning command adapter."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_planning_project(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_project(
        project_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update a project through the audited PM planning command adapter."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.update_planning_project(
                db,
                actor,
                project_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )


    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_project_milestone(
        project_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create an audited milestone inside one project."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_planning_milestone(
                db,
                actor,
                project_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_project_milestone(
        project_id: int,
        milestone_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update an audited milestone inside one project."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.update_planning_milestone(
                db,
                actor,
                project_id,
                milestone_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=REMOVAL_TOOL)
    async def agent_delete_project_milestone(
        project_id: int,
        milestone_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Delete an audited milestone inside one project."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.delete_planning_milestone(
                db,
                actor,
                project_id,
                milestone_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_iteration(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create an iteration through the audited PM planning command adapter."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_planning_iteration(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_iteration(
        iteration_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update an iteration through the audited PM planning command adapter."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.update_planning_iteration(
                db,
                actor,
                iteration_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_team_profile(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create a reusable team profile through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.create_planning_profile(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_team_profile(
        profile_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update a reusable team profile through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.update_planning_profile(
                db,
                actor,
                profile_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_team_member(
        iteration_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Add one iteration capacity owner through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.create_planning_team_member(
                db,
                actor,
                iteration_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_team_member(
        member_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update one iteration capacity owner through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.update_planning_team_member(
                db,
                actor,
                member_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_capacity_adjustment(
        member_id: int,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Show effective capacity for dated adjustments on one capacity row without recording them."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.preview_capacity_adjustment(db, actor, member_id, payload),
            preview=True,
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_apply_capacity_adjustment(
        member_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Record or withdraw dated adjustments on one capacity row; payload carries expected_revisions."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.apply_capacity_adjustment(
                db,
                actor,
                member_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_capacity_transfer(
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Show every row's effective capacity with a temporary transfer between rows of one person without recording it."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.preview_capacity_transfer(db, actor, payload),
            preview=True,
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_apply_capacity_transfer(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Lend capacity from source rows to a target row of the same person until a return date; payload carries expected_revisions."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.apply_capacity_transfer(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_capacity_transfer_withdrawal(
        group_token: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Show the capacity every row of a transfer gets back without recording it."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.preview_capacity_transfer_withdrawal(db, actor, group_token, payload),
            preview=True,
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_withdraw_capacity_transfer(
        group_token: str,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Return the lent capacity of every row of one transfer together; payload carries expected_revisions."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.withdraw_capacity_transfer(
                db,
                actor,
                group_token,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_replacement(task_id: int) -> dict[str, Any]:
        """Read the replacement or supersession disposition a task takes part in, as original, replacement or successor."""
        return await _tool_call(
            "planning:read",
            lambda db, actor: mcp_agent_tools.get_task_replacement(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_record_task_replacement(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Replace an unaccepted task with a fresh one; payload names the replacement, owner decision, base and carried runs."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.record_task_replacement(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_record_manual_provenance(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Record who executed resolved work delivered outside recorded runs; payload names the executor, head commit, commits, pull request or base, artifact revision and reason."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.record_manual_provenance(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_approvals(task_id: int) -> dict[str, Any]:
        """Read the owner's approvals recorded on a task, whether its brief makes one a start gate, and the approvals it waits on."""
        return await _tool_call(
            AGENT_TASK_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_task_approvals(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_record_owner_approval(task_id: int, payload: dict[str, Any], reason: str) -> dict[str, Any]:
        """Record the owner's approval of a task on the owner's instruction (the project's PM agent only); payload names the approver, approved_on, the current brief_revision and artifact_revision and a note. Advisory: it never accepts work."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.record_owner_approval(db, actor, task_id, payload, reason),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_task_postponement(task_id: int) -> dict[str, Any]:
        """Read a task's open or most recent postponement: reason, who decided, and each reactivation requirement with whether it is met."""
        return await _tool_call(
            AGENT_TASK_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_task_postponement(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_postpone_task(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Postpone planned, active or resolved leaf work (PM agent only); payload is {expected_version, reason, requirements, expected_claim_generation?, expected_running_run_ids?, expected_live_assignment_ids?}."""
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.postpone_task(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_reactivate_task(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Return postponed work to planned, or to resolved (PM agent only); payload is {expected_version, reason}."""
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.reactivate_task(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_github_reconciliation(task_id: int) -> dict[str, Any]:
        """Compare a task's submitted commits with its linked pull requests as last observed, with who acts next."""
        return await _tool_call(
            AGENT_TASK_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_github_reconciliation(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_run_github_catch_up(task_id: int) -> dict[str, Any]:
        """Read this task's own pull requests from GitHub for events a webhook never delivered, then return the reconciliation."""
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.run_github_catch_up(db, actor, task_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_delivery_time(task_id: Optional[int] = None, iteration_id: Optional[int] = None) -> dict[str, Any]:
        """Read elapsed delivery time by stage and wait, with what the history lacks, for one task or one iteration."""
        return await _tool_call(
            AGENT_TASK_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.get_delivery_time(db, actor, task_id=task_id, iteration_id=iteration_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_record_delivery_stages(task_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        """Report local qualification, waits with evidence or checks outside GitHub for a task you work or worked on.

        payload is {entries: [{stage, source, instance, external_id, attempt?, run_id?, revision, started_at?,
        finished_at?, outcome?}]}; stage is local_qualification, ci (checks of the pull request), main_checks (checks of
        its merge commit on the target branch, whatever its name) or wait. A wait has reason and evidence_url instead
        of revision and outcome. source names the system that did the work, not your client, and
        times are ISO 8601 texts with a zone. Repeating a report changes nothing. An editor withdraws entries with
        {void: [{source, instance, external_id, attempt?}]}.
        """
        return await _tool_call(
            ("work:execute", "verification:write", "tasks:write", "planning:write", "admin"),
            lambda db, actor: mcp_agent_tools.record_delivery_stages(db, actor, task_id, payload),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_list_delivery_dependencies(task_id: int) -> list[dict[str, Any]]:
        """List a task's delivery prerequisites with their ids, target branches, readiness and holds."""
        return await _tool_call(
            AGENT_TASK_READ_SCOPES,
            lambda db, actor: mcp_agent_tools.list_delivery_dependencies(db, actor, task_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_add_delivery_dependency(
        task_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Record a delivery prerequisite; payload is {kind, target_id, expected_version, target_branch?}."""
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.add_delivery_dependency(
                db,
                actor,
                task_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_retarget_delivery_dependency(
        task_id: int,
        edge_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Change or clear a task prerequisite's target branch; payload is {expected_version, target_branch} (null clears)."""
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.retarget_delivery_dependency(
                db,
                actor,
                task_id,
                edge_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_vacation(
        member_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Add one vacation period through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.create_planning_vacation(
                db,
                actor,
                member_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_update_vacation(
        vacation_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Update one vacation period through the audited team adapter."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.update_planning_vacation(
                db,
                actor,
                vacation_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_iteration_date_move(
        iteration_id: int,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        """Show each person's shortfall on each date of a proposed iteration start, end or calendar without saving it.

        payload takes start_date, end_date, calendar_id and additional_calendar_ids. Apply with
        agent_update_iteration, sending the same fields and the returned expected_revisions.
        """
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.preview_iteration_date_move(db, actor, iteration_id, payload),
            preview=True,
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_iteration_import(
        import_data: dict[str, Any],
        iteration_id: int | None = None,
    ) -> dict[str, Any]:
        """Show the exact tasks, dependencies, links, dates and team members a JSON plan import would create, change or remove, without writing anything.

        import_data is the import file's JSON object. Pass iteration_id to import into that
        iteration; omit it when the file creates a new iteration. The operator applies the
        reviewed result by sending the same file and the returned review_digest to the import
        route; the write is refused if the file or the target changed since this preview.
        """
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.preview_iteration_import(db, actor, iteration_id, import_data),
            preview=True,
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_preview_schedule(
        iteration_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Preview schedule changes without committing task dates."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.preview_planning_schedule(
                db,
                actor,
                iteration_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
            preview=True,
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_apply_schedule(
        iteration_id: int,
        expected_task_versions: dict[int, int],
        expected_input_digest: str,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Apply previewed schedule changes with task-version fencing."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.apply_planning_schedule(
                db,
                actor,
                iteration_id,
                {
                    "expected_task_versions": expected_task_versions,
                    "expected_input_digest": expected_input_digest,
                },
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_iterations() -> list[dict[str, Any]]:
        """List iterations."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_iterations(db))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_iteration(iteration_id: int) -> dict[str, Any] | None:
        """Get one iteration."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_iteration(db, iteration_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def agent_get_iteration_plan_readiness(iteration_id: int) -> dict[str, Any] | None:
        """Read the six plan checkpoints and their states, as the plan page shows them."""
        return await _tool_call(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.get_iteration_plan_readiness(db, iteration_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_iteration_summary(iteration_id: int) -> dict[str, Any] | None:
        """Return vacation-aware iteration progress and capacity totals."""
        return await _tool_call(
            ("planning:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_iteration_summary(db, iteration_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_iteration_gantt(iteration_id: int) -> dict[str, Any]:
        """Return the current read-only schedule and Gantt evidence."""
        return await _tool_call(
            ("planning:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_iteration_gantt(db, iteration_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_team_member_profiles() -> list[dict[str, Any]]:
        """List reusable team profiles with advisory capability skills."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_team_member_profiles(db),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_team_member_profile(profile_id: int) -> dict[str, Any] | None:
        """Return one reusable team profile with advisory capability skills."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.get_team_member_profile(db, profile_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_iteration_team(iteration_id: int) -> list[dict[str, Any]]:
        """List iteration capacity owners, profile details, and vacations."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_iteration_team(db, iteration_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_team_member_capacity(member_id: int) -> dict[str, Any] | None:
        """Return vacation-aware capacity for one iteration team member."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.get_team_member_capacity(db, member_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_team_member_workload(member_id: int) -> dict[str, Any] | None:
        """Return allocated, free, and percentage workload for one team member."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.get_team_member_workload(db, member_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_team_member_vacations(
        member_id: int,
    ) -> list[dict[str, Any]] | None:
        """Return explicit vacation periods for one iteration team member."""
        return await _tool_call(
            ("team:read", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_team_member_vacations(db, member_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_profile_skill_catalog() -> list[dict[str, Any]]:
        """Return code-owned advisory capability definitions."""
        return await _tool_call(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_profile_skill_catalog(db),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_agent_profile_presets() -> list[dict[str, Any]]:
        """Return reusable, human-reviewable agent profile presets."""
        return await _tool_call(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_agent_profile_presets(db),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_agent_routes() -> list[dict[str, Any]]:
        """Return the explainable, non-authorizing agent route index."""
        return await _tool_call(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_agent_routes(db),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_apply_agent_profile_preset(
        preset_key: str,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Apply one built-in preset through an actor-attributed exact receipt."""
        return await _tool_call(
            "team:write",
            lambda db, actor: mcp_agent_tools.apply_agent_profile_preset(
                db,
                actor,
                preset_key,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_projects() -> list[dict[str, Any]]:
        """List projects."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_projects(db))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_project(project_id: int) -> dict[str, Any] | None:
        """Get one project."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_project(db, project_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_project_summary(project_id: int) -> dict[str, Any] | None:
        """Get project summary."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_project_summary(db, project_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_project_milestones(
        project_id: int,
    ) -> list[dict[str, Any]] | None:
        """List project milestones in roadmap order."""
        return await _tool_call(
            ("planning:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.list_project_milestones(
                db, project_id
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_project_milestone(
        project_id: int,
        milestone_id: int,
    ) -> dict[str, Any] | None:
        """Get one milestone inside its project scope."""
        return await _tool_call(
            ("planning:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_project_milestone(
                db, project_id, milestone_id
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_project_updates(
        project_id: int,
    ) -> list[dict[str, Any]] | None:
        """List append-only project health and status updates."""
        return await _tool_call(
            ("planning:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.list_project_updates(db, project_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def agent_create_project_update(
        project_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Append an evidence-backed project update with agent attribution."""
        return await _tool_call(
            "reports:write",
            lambda db, actor: mcp_agent_tools.create_agent_project_update(
                db,
                actor,
                project_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_project_tasks(
        project_id: int,
        status: Optional[Literal["planned", "active", "resolved", "closed", "postponed", "canceled", "superseded"]] = None,
    ) -> list[dict[str, Any]] | None:
        """List project-linked tasks. Set status to a displayed state (planned, active, resolved, closed, postponed,
        canceled or superseded) for a flat list of the tasks in that state; canceled and superseded work keeps the status
        it had when it was withdrawn, so read displayed_state, not status, to see it."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_project_tasks(db, project_id, status))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_triage_items(
        active: Optional[bool] = True,
        statuses: Optional[list[str]] = None,
        q: Optional[str] = None,
        source: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        needs_details: Optional[bool] = None,
        labels: Optional[list[str]] = None,
    ) -> list[dict[str, Any]]:
        """List triage items. Set needs_details=true for only the open items (new, accepted, snoozed) missing a
        project, a label or a priority, or false for every other item. labels keeps only the items that hold every
        label named, compared exactly. Both apply before limit and offset, so page through the result with offset."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_triage_items(
                db,
                active=active,
                statuses=statuses,
                q=q,
                source=source,
                limit=limit,
                offset=offset,
                needs_details=needs_details,
                labels=labels,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_triage_item(triage_item_id: int) -> dict[str, Any] | None:
        """Get one triage item."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_triage_item(db, triage_item_id))

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_create_triage_item(
        payload: Annotated[dict[str, Any], WithJsonSchema(TRIAGE_CREATE_PAYLOAD_SCHEMA)],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Idempotently create a PM-controlled triage item.

        Required in the payload: title, project_hint_id, labels (at least one), priority_hint (1 to 10)
        and source (which run or review produced the item). A create that lacks any of them is refused
        with the missing fields, the valid projects and the existing label vocabulary. Also provide
        assignee_hint and iteration_hint_id when known; they stay optional."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_triage_item(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_classify_triage_item(
        triage_item_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently create an advisory triage classification suggestion."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.classify_triage_item(
                db,
                actor,
                triage_item_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_draft_triage_task(
        triage_item_id: int,
        payload: Optional[dict[str, Any]] = None,
    ) -> dict[str, Any] | None:
        """Draft transient task details for triage conversion."""
        return await _tool_call(
            "planning:read",
            lambda db, actor: mcp_agent_tools.draft_triage_task(db, triage_item_id, payload),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_update_triage_item(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently update editable triage metadata."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.update_triage_item(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_accept_triage_item(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently accept one triage item."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.accept_triage_item(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_decline_triage_item(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently decline one triage item."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.decline_triage_item(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_snooze_triage_item(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently snooze one triage item."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.snooze_triage_item(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_mark_triage_item_duplicate(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently mark one triage item as duplicate."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.mark_triage_item_duplicate(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_convert_triage_to_task(
        triage_item_id: int,
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Idempotently convert a locked triage item to one planned task."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.convert_triage_to_task(
                db,
                actor,
                triage_item_id,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_releases(project_id: int) -> list[dict[str, Any]] | None:
        """List releases for a project."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_releases_for_project(db, project_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_release(release_id: int) -> dict[str, Any] | None:
        """Get one release."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.get_release(db, release_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_release_deployments(project_id: int, release_id: int) -> list[dict[str, Any]] | None:
        """List a release's recorded deployments, newest first."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_release_deployments(db, project_id, release_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_record_release_deployment(
        project_id: int,
        release_id: int,
        environment: str,
        source_revision: str,
        deployed_at: str,
        acceptance_decision: str,
        receipt_digest: Optional[str] = None,
        downtime_seconds: Optional[int] = None,
        recovery_point_reference: Optional[str] = None,
    ) -> dict[str, Any] | None:
        """Record one deployment of a release with its acceptance decision and receipt digest.

        The deployment's identity is its environment, source revision and deployed
        time: repeating the same submission returns the recorded event with
        created=false, and the same identity with different facts is refused.
        """
        payload = {
            "environment": environment,
            "source_revision": source_revision,
            "deployed_at": deployed_at,
            "acceptance_decision": acceptance_decision,
            "receipt_digest": receipt_digest,
            "downtime_seconds": downtime_seconds,
            "recovery_point_reference": recovery_point_reference,
        }
        return await _tool_call(
            AGENT_TASK_WRITE_SCOPES,
            lambda db, actor: mcp_agent_tools.record_release_deployment(db, project_id, release_id, payload),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_get_release_by_version(project_id: int, version: str) -> dict[str, Any]:
        """Return the one eligible release for a project and version.

        Archived and canceled releases are never selected. No match is refused as
        release_version_not_found and more than one eligible match as
        release_version_ambiguous, each naming the release IDs involved, and a
        missing project as project_not_found, the same codes REST returns.
        """
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.find_release_by_version(db, project_id, version),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_preview_release_move(
        release_id: int,
        target_project_id: int,
        unlink_task_ids: Optional[list[int]] = None,
        expected_project_id: Optional[int] = None,
    ) -> dict[str, Any] | None:
        """Report every reason moving a release would be refused, and the links to resolve, without changing anything."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.check_release_move(
                db,
                release_id,
                target_project_id,
                unlink_task_ids=unlink_task_ids,
                expected_project_id=expected_project_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_move_release(
        release_id: int,
        target_project_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
        unlink_task_ids: Optional[list[int]] = None,
        expected_project_id: Optional[int] = None,
    ) -> dict[str, Any] | None:
        """Move a release to another project, keeping its ID, dates, notes, links and history.

        Needs project management permission in both projects. Linked tasks from
        another project and an eligible release with the same version in the
        destination are refused with nothing changed; list tasks in
        unlink_task_ids only to unlink them deliberately.
        """
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.move_release(
                db,
                actor,
                release_id,
                target_project_id,
                unlink_task_ids=unlink_task_ids,
                expected_project_id=expected_project_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_archive_release(
        release_id: int,
        reason: str,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
        superseded_by_release_id: Optional[int] = None,
    ) -> dict[str, Any] | None:
        """Archive a historical or duplicate release with its reason and the release that supersedes it.

        The release keeps its status, links and history but is no longer eligible
        for workspace_get_release_by_version.
        """
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.archive_release(
                db,
                actor,
                release_id,
                reason,
                superseded_by_release_id=superseded_by_release_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_label_groups(include_inactive: bool = False) -> list[dict[str, Any]]:
        """List governed label groups."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_label_groups(db, include_inactive))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_labels(
        group_id: Optional[int] = None,
        group_key: Optional[str] = None,
        include_inactive: bool = False,
    ) -> list[dict[str, Any]]:
        """List governed labels."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_labels(
                db,
                group_id=group_id,
                group_key=group_key,
                include_inactive=include_inactive,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_templates(
        template_type: Optional[str] = None,
        include_inactive: bool = False,
    ) -> list[dict[str, Any]]:
        """List work templates."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_templates(db, template_type, include_inactive),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_saved_views(view_type: Optional[str] = None) -> list[dict[str, Any]]:
        """List shared and system saved views."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.list_saved_views(db, view_type))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_external_links(entity_type: str, entity_id: int) -> list[dict[str, Any]]:
        """List external links for task, project, or release."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_external_links(db, entity_type, entity_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_create_task_github_link(
        task_id: int,
        url: str,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Link a GitHub URL to a task with an exact actor-attributed receipt."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_task_github_link(
                db,
                actor,
                task_id,
                url,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_create_release_github_link(
        release_id: int,
        url: str,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any] | None:
        """Link a GitHub pull request, commit, or tag to a release with an exact actor-attributed receipt."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_release_github_link(
                db,
                actor,
                release_id,
                url,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=REMOVAL_TOOL)
    async def workspace_delete_external_link(
        link_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Delete an external link with an exact actor-attributed receipt."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.delete_external_link(
                db,
                actor,
                link_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_search_request_sources(
        q: Optional[str] = None,
        source_type: Optional[str] = None,
        limit: int = 20,
    ) -> list[dict[str, Any]]:
        """Search request sources."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.search_request_sources(db, q, source_type, limit),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def workspace_list_request_source_links(target_type: str, target_id: int) -> list[dict[str, Any]]:
        """List request-source links for a target."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.list_request_source_links(db, target_type, target_id),
        )

    @mcp.tool(annotations=WRITE_TOOL)
    async def workspace_create_request_source_link(
        payload: dict[str, Any],
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Create a request-source link with an exact attributed receipt."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.create_request_source_link(
                db,
                actor,
                payload,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=REMOVAL_TOOL)
    async def workspace_unlink_request_source(
        link_id: int,
        idempotency_key: str,
        rationale: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        """Unlink a request source with an exact actor-attributed receipt."""
        return await _tool_call(
            "planning:write",
            lambda db, actor: mcp_agent_tools.unlink_request_source(
                db,
                actor,
                link_id,
                idempotency_key=idempotency_key,
                rationale=rationale,
                correlation_id=correlation_id,
            ),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def recommendations_for_task(task_id: int) -> list[dict[str, Any]] | None:
        """Return explainable assignee recommendations for a task."""
        return await _tool_call("tasks:read", lambda db, actor: mcp_agent_tools.recommend_assignees_for_task(db, task_id))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def recommendations_for_triage(
        triage_item_id: int,
        iteration_id: Optional[int] = None,
    ) -> list[dict[str, Any]] | None:
        """Return explainable assignee recommendations for triage intake."""
        return await _tool_call(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.recommend_assignees_for_triage(db, triage_item_id, iteration_id),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def system_get_runtime_config_status() -> dict[str, Any]:
        """Return redacted runtime configuration status. Requires admin scope."""
        return await _tool_call("admin", lambda db, actor: mcp_agent_tools.system_runtime_config_status(db))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def system_get_admin_settings() -> dict[str, Any]:
        """Return the runtime settings as an admin reader sees them. Requires the admin:read scope.

        Redacted: provider and GitHub endpoint URLs are reduced to their host, anything named or
        shaped like a key, token, password or credential is removed, and secrets appear only as
        set or unset flags. Each call is recorded in the command audit.
        """
        return await _admin_read_call(("/system-settings",), lambda db, reader: mcp_agent_tools.admin_read_settings(db, reader))

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def system_get_admin_team_setup_status(topology_key: str | None = None) -> dict[str, Any]:
        """Return desired, configured and runtime readiness of the agent team. Requires the admin:read scope.

        Redacted: fields that hold keys, tokens, secrets, passwords or credential delivery are
        removed and credential-shaped text is replaced. The read never changes the team and each
        call is recorded in the command audit.
        """
        return await _admin_read_call(
            ("/agent/team-setup/status",),
            lambda db, reader: mcp_agent_tools.admin_read_team_setup_status(db, reader, topology_key),
        )

    @mcp.tool(annotations=READ_ONLY_TOOL)
    async def system_get_admin_model_catalog(include_disabled: bool = False) -> dict[str, Any]:
        """Return the model catalog and the actor model bindings. Requires the admin:read scope.

        Returns {"catalog": [...], "bindings": [...]}. Redacted: fields that hold keys, tokens,
        secrets, passwords or credential references are removed and credential-shaped text is
        replaced. Each call is recorded in the command audit.
        """
        return await _admin_read_call(
            ("/agent/model-catalog", "/agent/model-bindings"),
            lambda db, reader: mcp_agent_tools.admin_read_model_catalog(db, reader, include_disabled),
        )

    @mcp.resource("workchord://tasks/{task_id}", mime_type="application/json")
    async def task_resource(task_id: str) -> str:
        """Task resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_task(db, actor, int(task_id)),
        )

    @mcp.resource("workchord://tasks/{task_id}/timeline", mime_type="application/json")
    async def task_timeline_resource(task_id: str) -> str:
        """Task timeline resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_task_timeline(db, actor, int(task_id)),
        )

    @mcp.resource("workchord://projects/{project_id}", mime_type="application/json")
    async def project_resource(project_id: str) -> str:
        """Project resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_project(db, int(project_id)),
        )

    @mcp.resource("workchord://triage/{triage_item_id}", mime_type="application/json")
    async def triage_resource(triage_item_id: str) -> str:
        """Triage item resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_triage_item(db, int(triage_item_id)),
        )

    @mcp.resource("workchord://iterations/{iteration_id}", mime_type="application/json")
    async def iteration_resource(iteration_id: str) -> str:
        """Iteration resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_iteration(db, int(iteration_id)),
        )

    @mcp.resource("workchord://releases/{release_id}", mime_type="application/json")
    async def release_resource(release_id: str) -> str:
        """Release resource."""
        return await _json_resource(
            "tasks:read",
            lambda db, actor: mcp_agent_tools.get_release(db, int(release_id)),
        )

    @mcp.resource("workchord://agent/capabilities", mime_type="application/json")
    async def agent_capabilities_resource() -> str:
        """Authenticated actor and server capability resource."""
        return await _json_resource(
            None,
            lambda db, actor: mcp_agent_tools.get_agent_capabilities(db, actor),
        )

    @mcp.resource("workchord://agent/actors", mime_type="application/json")
    async def agent_actor_roster_resource() -> str:
        """Authoritative secret-free exact-actor roster resource."""
        return await _json_resource(
            ("assignments:read", "assignments:write", "planning:read"),
            lambda db, actor: mcp_agent_tools.list_agent_actor_roster(db, actor),
        )

    @mcp.resource("workchord://agent/model-catalog", mime_type="application/json")
    async def agent_model_catalog_resource() -> str:
        """Provider-neutral model capability catalog resource."""
        return await _json_resource(
            ("planning:read", "admin"),
            lambda db, actor: mcp_agent_tools.list_agent_model_catalog(db, actor),
        )

    @mcp.resource(
        "workchord://agent/tasks/{task_id}/routing-assessment",
        mime_type="application/json",
    )
    async def task_routing_assessment_resource(task_id: str) -> str:
        """Current task-version-bound routing assessment resource."""
        return await _json_resource(
            ROUTING_READ_SCOPE_REQUIREMENT,
            lambda db, actor: mcp_agent_tools.get_task_routing_assessment(
                db,
                actor,
                int(task_id),
            ),
        )

    @mcp.resource("workchord://agent/me/work", mime_type="application/json")
    async def agent_work_resource() -> str:
        """Authenticated actor current/next work decision resource."""
        return await _json_resource(
            ("assignments:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_my_work(db, actor),
        )

    @mcp.resource("workchord://agent/me/reviews", mime_type="application/json")
    async def agent_reviews_resource() -> str:
        """Authenticated verifier assignment queue resource."""
        return await _json_resource(
            ("verification:read", "verification:write"),
            lambda db, actor: mcp_agent_tools.get_my_reviews(db, actor),
        )

    @mcp.resource("workchord://agent/tasks/{task_id}/context", mime_type="application/json")
    async def complete_task_context_resource(task_id: str) -> str:
        """Assignment-bound complete task context resource."""
        return await _json_resource(
            ("assignments:read", "tasks:read", "verification:read"),
            lambda db, actor: mcp_agent_tools.get_complete_task_context(
                db,
                actor,
                int(task_id),
            ),
        )

    @mcp.resource("workchord://agent/pipeline", mime_type="application/json")
    async def agent_pipeline_resource() -> str:
        """PM supervision pipeline resource."""
        return await _json_resource(
            "planning:read",
            lambda db, actor: mcp_agent_tools.get_agent_pipeline(db, actor),
        )

    @mcp.resource("workchord://agent/profile-skill-catalog", mime_type="application/json")
    async def profile_skill_catalog_resource() -> str:
        """Advisory capability catalog resource."""
        return await _json_resource(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_profile_skill_catalog(db),
        )

    @mcp.resource("workchord://agent/profile-presets", mime_type="application/json")
    async def agent_profile_presets_resource() -> str:
        """Agent profile preset resource."""
        return await _json_resource(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_agent_profile_presets(db),
        )

    @mcp.resource("workchord://agent/routes", mime_type="application/json")
    async def agent_routes_resource() -> str:
        """Explainable agent route index resource."""
        return await _json_resource(
            ("planning:read", "team:read", "tasks:read"),
            lambda db, actor: mcp_agent_tools.get_agent_routes(db),
        )

    @mcp.resource("workchord://skill-bundles/catalog", mime_type="application/json")
    async def agent_skill_catalog_resource() -> str:
        """Canonical distributable agent skill catalog resource."""
        return await _json_resource(
            _skill_bundle_scope_requirement(),
            lambda db, actor: mcp_agent_tools.get_agent_skill_catalog(),
        )

    @mcp.resource(
        "workchord://skill-bundles/{skill_name}/{skill_version}/manifest",
        mime_type="application/json",
    )
    async def agent_skill_manifest_resource(skill_name: str, skill_version: str) -> str:
        """Exact-version skill manifest resource."""
        return await _json_resource(
            _skill_bundle_scope_requirement(),
            lambda db, actor: mcp_agent_tools.get_agent_skill_manifest(
                skill_name,
                skill_version,
            ),
        )

    @mcp.resource(
        "workchord://skill-bundles/{skill_name}/{skill_version}/SKILL.md",
        mime_type="text/markdown",
    )
    async def agent_skill_entrypoint_resource(
        skill_name: str,
        skill_version: str,
    ) -> str:
        """Hash-verified exact-version SKILL.md resource."""
        return await _tool_call(
            _skill_bundle_scope_requirement(),
            lambda db, actor: mcp_agent_tools.get_agent_skill_entrypoint(
                skill_name,
                skill_version,
            ),
        )

    @mcp.resource(
        "workchord://skill-bundles/{skill_name}/{skill_version}/references/{reference_name}",
        mime_type="text/markdown",
    )
    async def agent_skill_reference_resource(
        skill_name: str,
        skill_version: str,
        reference_name: str,
    ) -> str:
        """Hash-verified direct Markdown reference from an exact skill version."""
        return await _tool_call(
            _skill_bundle_scope_requirement(),
            lambda db, actor: mcp_agent_tools.get_agent_skill_reference(
                skill_name,
                skill_version,
                reference_name,
            ),
        )

    @mcp.prompt()
    async def workchord_pm_role() -> str:
        """Point a PM client to the exact canonical controller role."""
        return await _skill_bundle_prompt(
            "Read workchord://agent/capabilities, resolve its recommended PM skill version, "
            "then read workchord://skill-bundles/workchord-pm/{version}/SKILL.md. "
            "Follow that controller skill and its referenced files; do not infer authority "
            "from profile capability matches."
        )

    @mcp.prompt()
    async def workchord_worker_role() -> str:
        """Point a worker client to the exact canonical assigned-work role."""
        return await _skill_bundle_prompt(
            "Read workchord://agent/capabilities, resolve its recommended worker skill version, "
            "then read workchord://skill-bundles/workchord-worker/{version}/SKILL.md. "
            "Follow that skill, call workchord://agent/me/work, and execute only the exact "
            "server-selected assignment."
        )

    @mcp.prompt()
    async def workchord_reviewer_role() -> str:
        """Point a reviewer client to the exact canonical verification role."""
        return await _skill_bundle_prompt(
            "Read workchord://agent/capabilities, resolve its recommended verifier skill version, "
            "then read workchord://skill-bundles/workchord-reviewer/{version}/SKILL.md. "
            "Follow that skill, read your review queue, and record a verdict only for the "
            "exact review assignment it returns."
        )

    @mcp.prompt()
    def task_implementation_brief(task_id: str) -> str:
        """Prompt for implementing one WorkChord task."""
        return (
            f"Use workchord://tasks/{task_id} and workchord://tasks/{task_id}/timeline. "
            "Summarize scope, blockers, acceptance criteria, and the exact next implementation steps."
        )

    @mcp.prompt()
    def triage_to_task_draft(triage_item_id: str) -> str:
        """Prompt for drafting a task from triage intake."""
        return (
            f"Use workchord://triage/{triage_item_id}. Draft a concise task title, detailed description, "
            "acceptance criteria, risks, and suggested labels without mutating the item."
        )

    @mcp.prompt()
    def task_progress_event(task_id: str) -> str:
        """Prompt for appending a structured task progress event."""
        return (
            f"Prepare an agent_append_task_event payload for task {task_id} with event_type, "
            "payload.summary, payload.next_steps, trace_id, span_id, and correlation_id."
        )

    @mcp.prompt()
    def blocker_explanation(task_id: str) -> str:
        """Prompt for explaining why a task is blocked."""
        return (
            f"Use workchord://tasks/{task_id} and its timeline to explain blockers, dependency state, "
            "claim state, and the lowest-risk unblocking action."
        )

    @mcp.prompt()
    def status_update_draft(project_id: str) -> str:
        """Prompt for drafting a project status update."""
        return (
            f"Use workchord://projects/{project_id} and related task/release tools. Draft a stakeholder update "
            "with progress, risks, decisions, and next steps."
        )

    return mcp


mcp = create_mcp_server()


def create_mcp_http_app() -> ASGIApp:
    """Return the authenticated Streamable HTTP MCP ASGI app."""
    return MCPHostValidationMiddleware(
        MCPAgentKeyMiddleware(mcp.streamable_http_app())
    )


def mount_mcp_http(app: Any, path: str) -> None:
    """Mount authenticated Streamable HTTP MCP at both `/path` and `/path/`."""
    normalized_path = path.rstrip("/")
    mcp_http_app = create_mcp_http_app()
    app.router.routes.append(
        Route(
            normalized_path,
            MCPExactPathAlias(mcp_http_app, normalized_path),
            include_in_schema=False,
        )
    )
    app.mount(normalized_path, mcp_http_app, name="mcp")


async def _run_standalone_transport(transport: str) -> None:
    """Run and dispose a standalone transport on one event loop."""

    try:
        if transport == "stdio":
            await mcp.run_stdio_async()
        else:
            await mcp.run_streamable_http_async()
    finally:
        await close_database()


def main(argv: Optional[list[str]] = None) -> None:
    """Run the standalone MCP server."""
    parser = argparse.ArgumentParser(description="Run WorkChord MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "streamable-http"],
        default="stdio",
        help="MCP transport to run",
    )
    args = parser.parse_args(argv)

    if args.transport == "stdio":
        try:
            has_key = _load_stdio_agent_key()
        except AgentKeyFileError as exc:
            print(str(exc), file=sys.stderr)
            raise SystemExit(2) from exc
        if not has_key:
            print(
                f"{MCP_AGENT_API_KEY_ENV} or {MCP_AGENT_API_KEY_FILE_ENV} "
                "is required for stdio MCP",
                file=sys.stderr,
            )
            raise SystemExit(2)

    if args.transport == "stdio":
        # Stdio MCP reserves stdout for protocol frames; startup output must go to stderr.
        with redirect_stdout(sys.stderr):
            asyncio.run(init_db())
    else:
        asyncio.run(init_db())
    asyncio.run(_run_standalone_transport(args.transport))


if __name__ == "__main__":
    main()
