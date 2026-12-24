# mcp_server Module

**Path:** `backend/app/mcp_server.py`

## Description

MCP server facade for external LLM-agent integrations.

MCP uses the shared principal/project authority and command owner. Its established bearer actor-key format is validated and normalized before resolution; conflicting credentials remain rejected. Schedule preview selects a rollback context and returns structured version conflicts through the tool boundary. Every tool is registered with one of three behavior declarations (read-only, write, removal), all closed-world, because a client with nobody to approve calls refuses a tool it must assume is destructive; only the three tools that remove a record are declared destructive.

A planning command rejected by the domain returns its scoped conflict code and public message over MCP. The PM can use the same reason reported by REST to refresh or reconcile the plan. An unexpected implementation exception retains the generic error response.

## Imports

| Source | Symbols |
|--------|---------|
| `app` | `mcp_agent_tools` |
| `app.admin_read` | `ADMIN_READ_SCOPE`, `record_admin_read` |
| `app.agent_key_file` | `AgentKeyFileError`, `read_agent_key_file` |
| `app.authority` | `AGENT_TASK_READ_SCOPES`, `AGENT_TASK_WRITE_SCOPES`, `AuthorityError`, `require_project` |
| `app.commands` | `command_transaction`, `AggregateVersionConflict`, `HierarchyScopeError`, `PlanningConflict`, `AggregateVersionConflict`, `HierarchyScopeError` |
| `app.config` | `get_settings` |
| `app.database` | `async_session_maker`, `close_database`, `init_db` |
| `app.http_authority` | `resolve_http_identity` |
| `app.maintenance` | `MaintenanceModeError`, `enforce_mcp_access`, `scope_requirement_is_mutating` |
| `app.models.agent` | `AgentActor` |
| `app.mutation_versions` | `MissingMutationRevision` |
| `app.project_access` | `EXPLAINED_STATUSES`, `db_project_access_notice` |
| `app.refusal_next_steps` | `ReviewRefused` |
| `app.routers.agent` | `admin_reader_actor` |
| `app.schemas.agent` | `AgentPipelinePage`, `AgentPipelinePageQuery`, `AgentRetainedOutputAttestation` |
| `app.schemas.task_model_choice` | `SetTaskModel` |
| `app.services.agent_model_catalog_service` | `AgentModelConflictError` |
| `app.services.agent_routing_service` | `AgentRoutingConflictError` |
| `app.services.agent_service` | `AgentConflictError`, `AgentPermissionError`, `AgentService`, `actor_has_scope`, `require_scope`, `actor_scopes` |
| `app.services.agent_team_setup_service` | `AgentTeamSetupConflictError` |
| `app.services.execution_reconciliation` | `reconcile_execution_request` |
| `app.services.identity_service` | `IdentityService` |
| `app.services.model_card_service` | `CARD_READ_SCOPES`, `ModelCardRefusedError` |
| `app.services.operating_teams` | `actor_directory`, `actor_directory`, `resolve_project_team` |
| `app.services.planning_window_reconciliation` | `reconcile_window` |
| `app.services.pm_harness_service` | `observe_pm_harness` |
| `app.services.pm_ownership_service` | `begin_pm_command` |
| `app.services.retained_planning_output` | `attest_retained_output` |
| `app.services.review_evidence` | `record_review_evidence` |
| `app.services.supplier_quota_service` | `QUOTA_REPORT_SCOPES`, `SupplierQuotaError`, `require_quota_report_scope` |
| `app.services.task_model_choice` | `TaskModelChoiceService`, `TaskModelChoiceService` |
| `app.services.task_service` | `TaskVersionConflictError` |
| `app.services.triage_service` | `TriageConflictError` |
| `app.utils.source_link_policy` | `SourceLinkRefused` |
| `argparse` | `argparse` |
| `asyncio` | `asyncio` |
| `collections.abc` | `Mapping` |
| `contextlib` | `asynccontextmanager`, `redirect_stdout` |
| `contextvars` | `ContextVar` |
| `dataclasses` | `replace` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `mcp.server.fastmcp` | `FastMCP` |
| `mcp.server.fastmcp.exceptions` | `ToolError` |
| `mcp.server.transport_security` | `TransportSecuritySettings` |
| `mcp.types` | `ToolAnnotations` |
| `os` | `os` |
| `pydantic` | `Field`, `ValidationError`, `WithJsonSchema` |
| `starlette.requests` | `Request` |
| `starlette.responses` | `PlainTextResponse` |
| `starlette.routing` | `Route` |
| `starlette.types` | `ASGIApp`, `Receive`, `Scope`, `Send` |
| `sys` | `sys` |
| `typing` | `Annotated`, `Any`, `AsyncIterator`, `Callable`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/mcp_server.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/mcp_server.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (49) |
| Outbound | `backend` (34) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 3 | 1 |

> All 83 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [MCPAuthError](../entities/MCPAuthError.md) | Class | 60 | `PermissionError` | Raised when MCP agent authentication fails. |
| [MCPHostValidationMiddleware](../entities/MCPHostValidationMiddleware.md) | Class | 83 | — | Reject untrusted MCP Host/Origin values before database authentication. |
| [MCPAgentKeyMiddleware](../entities/MCPAgentKeyMiddleware.md) | Class | 118 | — | Extract and validate MCP HTTP agent credentials before protocol handling. |
| [MCPExactPathAlias](../entities/MCPExactPathAlias.md) | Class | 167 | — | Route exact MCP mount path requests into the Streamable HTTP root app. |
| [ScopeRequirement](../entities/ScopeRequirement.md) | Type alias | 249 | `Optional[str \| tuple[str, ...]]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_mcp_transport_security_settings` | `() -> TransportSecuritySettings` | — | Build the explicit Host/Origin allowlist shared by mounted and standalone MCP. |
| `_allowed_transport_value` | `(value: str, allowed_values: list[str]) -> bool` | — | — |
| `set_mcp_session_factory` | `(factory: Callable[[], Any]) -> None` | — | Override the DB session factory for tests. |
| `reset_mcp_session_factory` | `() -> None` | — | Restore the production DB session factory. |
| `_open_db_session` | *(async)* `() -> AsyncIterator[Any]` | `@asynccontextmanager` | Open a DB session from either production async factory or test override. |
| `_agent_key_from_scope` | `(scope: Scope) -> Optional[str]` | — | Extract agent API key from HTTP MCP headers. |
| `_current_agent_key` | `() -> Optional[str]` | — | Return the HTTP or stdio MCP agent key. |
| `_load_stdio_agent_key` | `() -> bool` | — | Prepare the stdio key from the environment or the configured key file. |
| `_authenticate_agent_key` | *(async)* `(db: Any, api_key: str) -> AgentActor` | — | Authenticate a real agent actor and reject bootstrap execution. |
| `_skill_bundle_scope_requirement` | `() -> ScopeRequirement` | — | Match MCP skill delivery to the configured REST public/private mode. |
| `_require_scope_requirement` | `(actor: AgentActor, required: ScopeRequirement) -> None` | — | Require one scope or any scope from an explicit alternative set. |
| `_agent_context` | *(async)* `(required_scope: ScopeRequirement = None, *, preview = False, observe = True) -> AsyncIterator[tuple[Any, AgentActor]]` | `@asynccontextmanager` | Open an authenticated MCP agent DB context. |
| `_reads_as_missing` | `(exc: Exception) -> bool` | — | — |
| `_validation_error_entry` | `(error: Mapping[str, Any]) -> dict[str, Any]` | — | One refused field: the type, location and reason text REST gives, and nothing else. |
| `_structured_tool_error` | `(exc: Exception, *, access_notice: dict[str, Any] \| None = None) -> str` | — | Return stable, machine-readable conflict and validation errors. |
| `_admin_read_context` | *(async)* `(*routes: str) -> AsyncIterator[tuple[Any, AgentActor]]` | `@asynccontextmanager` | Open the context of an admin:read read: the agent's own key, read-only, audited per route. |
| `_admin_read_call` | *(async)* `(routes: tuple[str, ...], func: Callable[[Any, AgentActor], Any]) -> Any` | — | Run an admin:read tool with the same error mapping as every service-backed tool. |
| `_tool_call` | *(async)* `(required_scope: ScopeRequirement, func: Callable[[Any, AgentActor], Any], *, preview = False, observe = True) -> Any` | — | Run a service-backed MCP tool and return MCP-safe errors. |
| `_json_resource` | *(async)* `(required_scope: ScopeRequirement, func: Callable[[Any, AgentActor], Any]) -> str` | — | Return a JSON resource payload through the authenticated MCP context. |
| `_skill_bundle_prompt` | *(async)* `(value: str) -> str` | — | Authenticate and authorize one role prompt under bundle delivery policy. |
| `create_mcp_server` | `() -> FastMCP` | — | Create the WorkChord FastMCP server. |
| `create_mcp_http_app` | `() -> ASGIApp` | — | Return the authenticated Streamable HTTP MCP ASGI app. |
| `mount_mcp_http` | `(app: Any, path: str) -> None` | — | Mount authenticated Streamable HTTP MCP at both `/path` and `/path/`. |
| `_run_standalone_transport` | *(async)* `(transport: str) -> None` | — | Run and dispose a standalone transport on one event loop. |
| `main` | `(argv: Optional[list[str]] = None) -> None` | — | Run the standalone MCP server. |
