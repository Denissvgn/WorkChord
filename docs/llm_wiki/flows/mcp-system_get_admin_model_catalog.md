# system_get_admin_model_catalog

**Entry point:** `system_get_admin_model_catalog` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [admin_read](../modules/admin_read.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), and 22 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [admin_read](../modules/admin_read.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_routing](../modules/agent_routing.md)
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
- [query_limits](../modules/query_limits.md)
- [routers_agent](../modules/routers_agent.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as system_get_admin_model_catalog
    participant p1 as _admin_read_call
    participant p2 as admin_read_model_catalog
    participant p3 as enforce_mcp_access
    participant p4 as _admin_read_context
    participant p5 as _admin_read_payload
    participant p6 as AgentModelCatalogService.list_catalog
    participant p7 as AgentModelCatalogService.list_bindings
    participant p8 as get_settings
    participant p9 as redact_admin_read
    participant p10 as AgentModelCatalogService._require_read
    participant p11 as command_transaction
    participant p12 as _authenticate_agent_key
    participant p13 as IdentityService.actor_context
    participant p14 as record_admin_read
    participant p15 as admin_reader_actor
    participant p16 as AgentModelCatalogService._with_model_cards
    participant p17 as AgentModelCatalogService._with_model_capacity
    participant p18 as AgentModelCatalogService._with_binding_capacity
    participant p19 as AgentModelCatalogService.binding_response
    participant p20 as SupplierCapacityService.model_capacities
    participant p21 as SupplierCapacityService.binding_capacities
    participant p22 as actor_has_scope
    participant p23 as AgentService.authenticate
    participant p24 as require_identity_writes
    participant p25 as process_reactivation_checks
    participant p26 as DeliveryDependencyService.reconcile
    participant p27 as check_pending_prerequisites
    participant p28 as DiscussionService.enqueue
    participant p29 as ToolError
    participant p30 as func
    p0->>p1: _admin_read_call
    p0->>p2: admin_read_model_catalog
    p1->>p3: enforce_mcp_access
    p1->>p4: _admin_read_context
    p2->>p5: _admin_read_payload
    p2->>p6: AgentModelCatalogService.list_catalog
    p2->>p7: AgentModelCatalogService.list_bindings
    p3->>p8: get_settings
    p5->>p9: redact_admin_read
    p6->>p10: AgentModelCatalogService._require_read
    p4->>p11: command_transaction
    p4->>p12: _authenticate_agent_key
    p4->>p13: IdentityService.actor_context
    p4->>p14: record_admin_read
    p4->>p15: admin_reader_actor
    p6->>p16: AgentModelCatalogService._with_model_cards
    p6->>p17: AgentModelCatalogService._with_model_capacity
    p7->>p18: AgentModelCatalogService._with_binding_capacity
    p7->>p19: AgentModelCatalogService.binding_response
    p17->>p20: SupplierCapacityService.model_capacities
    p18->>p21: SupplierCapacityService.binding_capacities
    p10->>p22: actor_has_scope
    p12->>p23: AgentService.authenticate
    p13->>p24: require_identity_writes
    p11->>p25: process_reactivation_checks
    p11->>p26: DeliveryDependencyService.reconcile
    p11->>p27: check_pending_prerequisites
    p11->>p28: DiscussionService.enqueue
    p1-->>p29: ToolError(_structured_tool_error(...))
    p1-->>p30: func(db, reader)
```

> Call sequence diagram shows 30 of 519 interactions; 489 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 134 (133 omitted); unresolved 1 of 250 (249 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 146 groups; 138 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 136; effect analysis evaluated: 97, partial: 3, unavailable: 36. Counts include steps omitted from the displayed trace.

Collector observations for 100 source steps with known totals: observed: 476, emitted: 466, omitted: 10. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `system_get_admin_model_catalog` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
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
    s1["1. system_get_admin_model_catalog"]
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
| `system_get_admin_model_catalog` | `include_disabled: bool` | - | - | `...` |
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
| system_get_admin_model_catalog | _admin_read_call | 3039 | `_admin_read_call((...), ...)` |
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
| step_limit | `system_get_admin_model_catalog` | `first 12 steps` | 0 |
| truncated_flow | `system_get_admin_model_catalog` | `depth limit` | 0 |

## Behavior

MCP read for an agent key holding `admin:read`. Inside the admin-read context it records one `admin_read` audit row for each of `/agent/model-catalog` and `/agent/model-bindings`, then returns `{"catalog": [...], "bindings": [...]}` as the two REST reads return them to an admin reader, optionally including disabled entries. Both payloads pass the admin-read redaction (credential fields removed, credential-shaped text replaced). Nothing is written apart from the audit rows.
