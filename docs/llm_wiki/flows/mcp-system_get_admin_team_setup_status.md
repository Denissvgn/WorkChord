# system_get_admin_team_setup_status

**Entry point:** `system_get_admin_team_setup_status` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [admin_read](../modules/admin_read.md), [agent_service](../modules/agent_service.md), [agent_team_setup](../modules/agent_team_setup.md), and 21 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [admin_read](../modules/admin_read.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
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
- [schemas_network_access](../modules/schemas_network_access.md)
- [services_network_access](../modules/services_network_access.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as system_get_admin_team_setup_status
    participant p1 as _admin_read_call
    participant p2 as admin_read_team_setup_status
    participant p3 as enforce_mcp_access
    participant p4 as _admin_read_payload
    participant p5 as _admin_read_context
    participant p6 as AgentTeamSetupService.status
    participant p7 as get_settings
    participant p8 as redact_admin_read
    participant p9 as AgentTeamSetupService._select_status_topology
    participant p10 as command_transaction
    participant p11 as AgentTeamSetupService._absent_steps
    participant p12 as _authenticate_agent_key
    participant p13 as AgentTeamSetupService._status_for_topology
    participant p14 as IdentityService.actor_context
    participant p15 as record_admin_read
    participant p16 as admin_reader_actor
    participant p17 as AgentService.authenticate
    participant p18 as require_identity_writes
    participant p19 as process_reactivation_checks
    participant p20 as DeliveryDependencyService.reconcile
    participant p21 as require_scope
    participant p22 as check_pending_prerequisites
    participant p23 as DiscussionService.enqueue
    participant p24 as _member_contract_outdated
    participant p25 as AgentTeamSetupService._handoff
    participant p26 as preset_scopes_held
    participant p27 as AgentTeamSetupService._runtime_identity_status
    participant p28 as _canonical_json
    participant p29 as ToolError
    participant p30 as func
    p0->>p1: _admin_read_call
    p0->>p2: admin_read_team_setup_status
    p1->>p3: enforce_mcp_access
    p2->>p4: _admin_read_payload
    p1->>p5: _admin_read_context
    p2->>p6: AgentTeamSetupService.status
    p3->>p7: get_settings
    p4->>p8: redact_admin_read
    p6->>p9: AgentTeamSetupService._select_status_topology
    p5->>p10: command_transaction
    p6->>p11: AgentTeamSetupService._absent_steps
    p5->>p12: _authenticate_agent_key
    p6->>p13: AgentTeamSetupService._status_for_topology
    p5->>p14: IdentityService.actor_context
    p5->>p15: record_admin_read
    p5->>p16: admin_reader_actor
    p12->>p17: AgentService.authenticate
    p14->>p18: require_identity_writes
    p10->>p19: process_reactivation_checks
    p10->>p20: DeliveryDependencyService.reconcile
    p9->>p21: require_scope
    p10->>p22: check_pending_prerequisites
    p10->>p23: DiscussionService.enqueue
    p13->>p24: _member_contract_outdated
    p13->>p25: AgentTeamSetupService._handoff
    p13->>p26: preset_scopes_held
    p13->>p27: AgentTeamSetupService._runtime_identity_status
    p13->>p28: _canonical_json
    p1-->>p29: ToolError(_structured_tool_error(...))
    p1-->>p30: func(db, reader)
```

> Call sequence diagram shows 30 of 587 interactions; 557 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 173 (172 omitted); unresolved 1 of 251 (250 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 148 groups; 140 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 164; effect analysis evaluated: 105, partial: 3, unavailable: 56. Counts include steps omitted from the displayed trace.

Collector observations for 108 source steps with known totals: observed: 496, emitted: 473, omitted: 23. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `system_get_admin_team_setup_status` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `_admin_read_call` | `available` | `partial` | `available` | `12` | `11` | `1` |
| `enforce_mcp_access` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `scope_requirement_is_mutating` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tuple (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scope.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scope.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. system_get_admin_team_setup_status"]
    s2["2. _admin_read_call"]
    s3["3. enforce_mcp_access"]
    s4["4. get_settings"]
    s5["5. Settings"]
    s6["6. scope_requirement_is_mutating"]
    s7["7. isinstance (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s8["8. tuple (backend/app/maintenance.p…e_requirement_is_mutating)"]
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
    s6 -. "tuple (backend/app/maintenance.p…e_requirement_is_mutating)(required_scope)" .-> s8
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
| `system_get_admin_team_setup_status` | `topology_key: str \| None` | - | - | `...` |
| `_admin_read_call` | `routes: tuple[str, ...]`, `func: Callable[[Any, AgentActor], Any]` | `ToolError`, `AuthorityError`, `MCPAuthError`, `MaintenanceModeError`, `AgentRoutingConflictError`, `AgentTeamSetupConflictError`, `AgentModelConflictError`, `AgentConflictError` | - | `...` |
| `enforce_mcp_access` | `required_scope: Any` | - | - | `none` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `scope_requirement_is_mutating` | `required_scope: Any` | - | - | `False`, `...` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `tuple (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `scope.endswith` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `scope.endswith` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| system_get_admin_team_setup_status | _admin_read_call | 3026 | `_admin_read_call((...), ...)` |
| _admin_read_call | enforce_mcp_access | 401 | `enforce_mcp_access(None)` |
| enforce_mcp_access | get_settings | 112 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| enforce_mcp_access | scope_requirement_is_mutating | 113 | `scope_requirement_is_mutating(required_scope)` |
| scope_requirement_is_mutating | isinstance (backend/app/maintenance.p…e_requirement_is_mutating) | 100 | `isinstance(required_scope, str)` |
| scope_requirement_is_mutating | tuple (backend/app/maintenance.p…e_requirement_is_mutating) | 100 | `tuple(required_scope)` |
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
| step_limit | `system_get_admin_team_setup_status` | `first 12 steps` | 0 |
| truncated_flow | `system_get_admin_team_setup_status` | `depth limit` | 0 |

## Behavior

MCP read for an agent key holding `admin:read`. Inside the admin-read context (read-only authority, transient admin reader, one `admin_read` audit row for `/agent/team-setup/status`) it returns the desired, configured and runtime readiness of the agent team, optionally for one `topology_key`, as `GET /agent/team-setup/status` returns it to an admin reader. Fields holding keys, tokens, secrets, passwords or credential delivery are removed and credential-shaped text is replaced. The read never changes the team.
