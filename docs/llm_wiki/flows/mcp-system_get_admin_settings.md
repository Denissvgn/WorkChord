# system_get_admin_settings

**Entry point:** `system_get_admin_settings` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [app_maintenance](../modules/app_maintenance.md), and 20 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [mcp_server](../modules/mcp_server.md)
- [models_agent](../modules/models_agent.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_system_settings](../modules/schemas_system_settings.md)
- [settings_read](../modules/settings_read.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as system_get_admin_settings
    participant p1 as _admin_read_call
    participant p2 as admin_read_settings
    participant p3 as enforce_mcp_access
    participant p4 as RuntimeSettingsService.system_response
    participant p5 as _admin_read_context
    participant p6 as redact_system_settings
    participant p7 as _admin_read_payload
    participant p8 as get_settings
    participant p9 as redact_admin_read
    participant p10 as RuntimeSettingsService.app_response
    participant p11 as RuntimeSettingsService.llm_response
    participant p12 as command_transaction
    participant p13 as RuntimeSettingsService.github_response
    participant p14 as _authenticate_agent_key
    participant p15 as RuntimeSettingsService.web_intake_response
    participant p16 as IdentityService.actor_context
    participant p17 as record_admin_read
    participant p18 as admin_reader_actor
    participant p19 as RuntimeSettingsService.resolve
    participant p20 as AgentService.authenticate
    participant p21 as RuntimeSettingsService._field_sources
    participant p22 as require_identity_writes
    participant p23 as process_reactivation_checks
    participant p24 as DeliveryDependencyService.reconcile
    participant p25 as check_pending_prerequisites
    participant p26 as DiscussionService.enqueue
    participant p27 as RuntimeSettingsService._definition
    participant p28 as RuntimeSettingsService.has_secret
    participant p29 as ToolError
    participant p30 as func
    p0->>p1: _admin_read_call
    p0->>p2: admin_read_settings
    p1->>p3: enforce_mcp_access
    p2->>p4: RuntimeSettingsService.system_response
    p1->>p5: _admin_read_context
    p2->>p6: redact_system_settings
    p2->>p7: _admin_read_payload
    p3->>p8: get_settings
    p7->>p9: redact_admin_read
    p4->>p10: RuntimeSettingsService.app_response
    p4->>p11: RuntimeSettingsService.llm_response
    p5->>p12: command_transaction
    p4->>p13: RuntimeSettingsService.github_response
    p5->>p14: _authenticate_agent_key
    p4->>p15: RuntimeSettingsService.web_intake_response
    p5->>p16: IdentityService.actor_context
    p5->>p17: record_admin_read
    p5->>p18: admin_reader_actor
    p10->>p19: RuntimeSettingsService.resolve
    p14->>p20: AgentService.authenticate
    p10->>p21: RuntimeSettingsService._field_sources
    p16->>p22: require_identity_writes
    p12->>p23: process_reactivation_checks
    p12->>p24: DeliveryDependencyService.reconcile
    p12->>p25: check_pending_prerequisites
    p12->>p26: DiscussionService.enqueue
    p19->>p27: RuntimeSettingsService._definition
    p21->>p28: RuntimeSettingsService.has_secret
    p1-->>p29: ToolError(_structured_tool_error(...))
    p1-->>p30: func(db, reader)
```

> Call sequence diagram shows 30 of 422 interactions; 392 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 108 (107 omitted); unresolved 1 of 158 (157 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/config.py:get_settings` | 4 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/maintenance.py:enforce_mcp_access` | 3 | [backend/app/maintenance.py](../modules/app_maintenance.md) | internal | 2 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 6 | - | external | 4 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 6 | - | unresolved | 3 |
| `backend/app/mcp_server.py:_admin_read_context` | 15 | [backend/app/mcp_server.py](../modules/mcp_server.md) | internal | 3 |
| `backend/app/mcp_server.py:_current_agent_key` | 16 | - | unresolved | 1 |
| `backend/app/mcp_server.py:_current_agent_key` | 16 | - | external | 1 |
| `backend/app/mcp_server.py:_open_db_session` | 20 | - | unresolved | 1 |
> Omission summary shows 8 of 130 groups; 122 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 157; effect analysis evaluated: 105, partial: 2, unavailable: 50. Counts include steps omitted from the displayed trace.

Collector observations for 107 source steps with known totals: observed: 429, emitted: 420, omitted: 9. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `system_get_admin_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_admin_read_call` | `available` | `partial` | `available` | `12` | `11` | `1` |
| `enforce_mcp_access` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `scope_requirement_is_mutating` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tuple` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scope.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scope.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. system_get_admin_settings"]
    s2["2. _admin_read_call"]
    s3["3. enforce_mcp_access"]
    s4["4. get_settings"]
    s5["5. Settings"]
    s6["6. scope_requirement_is_mutating"]
    s7["7. isinstance (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s8["8. tuple"]
    s9["9. any (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s10["10. scope.endswith"]
    s11["11. any (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s12["12. scope.endswith"]
    s1 -->|"_admin_read_call((...), ...)"| s2
    s2 -->|"enforce_mcp_access(None)"| s3
    s3 -->|"get_settings(data not statically known)"| s4
    s4 -->|"Settings(data not statically known)"| s5
    s3 -->|"scope_requirement_is_mutating(required_scope)"| s6
    s6 -. "isinstance (backend/app/maintenance.p…e_requirement_is_mutating)(required_scope, str)" .-> s7
    s6 -. "tuple(required_scope)" .-> s8
    s6 -. "any (backend/app/maintenance.p…e_requirement_is_mutating)(...)" .-> s9
    s6 -. "scope.endswith(':read')" .-> s10
    s6 -. "any (backend/app/maintenance.p…e_requirement_is_mutating)(...)" .-> s11
    s6 -. "scope.endswith(':write')" .-> s12
    click s1 "../modules/mcp_server.md"
    click s2 "../modules/mcp_server.md"
    click s3 "../modules/app_maintenance.md"
    click s4 "../modules/config.md"
    click s5 "../modules/config.md"
    click s6 "../modules/app_maintenance.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `system_get_admin_settings` | - | - | - | `...` |
| `_admin_read_call` | `routes: tuple[str, ...]`, `func: Callable[[Any, AgentActor], Any]` | `ToolError`, `AuthorityError`, `MCPAuthError`, `MaintenanceModeError`, `AgentRoutingConflictError`, `AgentTeamSetupConflictError`, `AgentModelConflictError`, `AgentConflictError` | - | `...` |
| `enforce_mcp_access` | `required_scope: Any` | - | - | `none` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `scope_requirement_is_mutating` | `required_scope: Any` | - | - | `False`, `...` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `tuple` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `scope.endswith` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `scope.endswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| system_get_admin_settings | _admin_read_call | 3016 | `_admin_read_call((...), ...)` |
| _admin_read_call | enforce_mcp_access | 401 | `enforce_mcp_access(None)` |
| enforce_mcp_access | get_settings | 112 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| enforce_mcp_access | scope_requirement_is_mutating | 113 | `scope_requirement_is_mutating(required_scope)` |
| scope_requirement_is_mutating | isinstance (backend/app/maintenance.p…e_requirement_is_mutating) | 100 | `isinstance(required_scope, str)` |
| scope_requirement_is_mutating | tuple | 100 | `tuple(required_scope)` |
| scope_requirement_is_mutating | any (backend/app/maintenance.p…e_requirement_is_mutating) | 101 | `any(...)` |
| scope_requirement_is_mutating | scope.endswith | 101 | `scope.endswith(':read')` |
| scope_requirement_is_mutating | any (backend/app/maintenance.p…e_requirement_is_mutating) | 102 | `any(...)` |
| scope_requirement_is_mutating | scope.endswith | 103 | `scope.endswith(':write')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `scope_requirement_is_mutating` | `isinstance` | 100 |
| external_call | `scope_requirement_is_mutating` | `any` | 101 |
| unresolved_call | `scope_requirement_is_mutating` | `scope.endswith` | 101 |
| external_call | `scope_requirement_is_mutating` | `any` | 102 |
| unresolved_call | `scope_requirement_is_mutating` | `scope.endswith` | 103 |
| step_limit | `system_get_admin_settings` | `first 12 steps` | 0 |
| truncated_flow | `system_get_admin_settings` | `depth limit` | 0 |

## Behavior

MCP read for an agent key holding the `admin:read` scope. It opens the admin-read context: the key is authenticated, the authority is marked admin-read and read-only, one `admin_read` audit row names the `/system-settings` route template, and the read runs as a transient admin reader rather than the stored actor. It returns the runtime settings exactly as `GET /system-settings` returns them to an admin reader, after the same redaction: provider and GitHub URLs reduced to their host, key-, token-, password- and credential-shaped fields removed, secrets shown only as set or unset. Errors map to structured tool errors; nothing is changed.
