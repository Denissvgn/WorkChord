# agent_create_task_routing_assessment

**Entry point:** `agent_create_task_routing_assessment` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_routing](../modules/agent_routing.md), [agent_routing_observability](../modules/agent_routing_observability.md), and 32 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_routing](../modules/agent_routing.md)
- [agent_routing_observability](../modules/agent_routing_observability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [app_project_access](../modules/app_project_access.md)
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
- [not_found](../modules/not_found.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [routing_qualification_key_service](../modules/routing_qualification_key_service.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as agent_create_task_routing_assessment
    participant p1 as _tool_call
    participant p2 as create_task_routing_assessment
    participant p3 as enforce_mcp_access
    participant p4 as AgentRoutingService.create_assessment
    participant p5 as _agent_context
    participant p6 as db_project_access_notice
    participant p7 as _planning_command_context
    participant p8 as _structured_tool_error
    participant p9 as get_settings
    participant p10 as project_access_notice
    participant p11 as AgentRoutingService._require_assessment_write
    participant p12 as command_transaction
    participant p13 as AgentRoutingService._assessment_replay
    participant p14 as _authenticate_agent_key
    participant p15 as AgentRoutingService._lock_task
    participant p16 as _require_scope_requirement
    participant p17 as IdentityService.actor_context
    participant p18 as AgentRoutingService._require_preview_rollout
    participant p19 as begin_pm_command
    participant p20 as observe_pm_harness
    participant p21 as require_known_qualification_keys
    participant p22 as record_routing_operational_event
    participant p23 as with_next_step
    participant p24 as require_scope
    participant p25 as lock_planning
    participant p26 as AgentRoutingService.lock_selection_inputs
    participant p27 as AgentTeamSetupService.readiness_gate
    participant p28 as build_routing_operational_payload
    participant p29 as ToolError
    participant p30 as TaskRoutingAssessmentCommand.model_validate
    p0->>p1: _tool_call
    p0->>p2: create_task_routing_assessment
    p1->>p3: enforce_mcp_access
    p2->>p4: AgentRoutingService.create_assessment
    p1->>p5: _agent_context
    p1->>p6: db_project_access_notice
    p2->>p7: _planning_command_context
    p1->>p8: _structured_tool_error
    p3->>p9: get_settings
    p6->>p10: project_access_notice
    p4->>p11: AgentRoutingService._require_assessment_write
    p5->>p12: command_transaction
    p4->>p13: AgentRoutingService._assessment_replay
    p5->>p14: _authenticate_agent_key
    p4->>p15: AgentRoutingService._lock_task
    p5->>p16: _require_scope_requirement
    p5->>p17: IdentityService.actor_context
    p4->>p18: AgentRoutingService._require_preview_rollout
    p5->>p19: begin_pm_command
    p5->>p20: observe_pm_harness
    p4->>p21: require_known_qualification_keys
    p4->>p22: record_routing_operational_event
    p10->>p23: with_next_step
    p16->>p24: require_scope
    p19->>p25: lock_planning
    p15->>p26: AgentRoutingService.lock_selection_inputs
    p18->>p27: AgentTeamSetupService.readiness_gate
    p22->>p28: build_routing_operational_payload
    p1-->>p29: ToolError(_structured_tool_error(...))
    p2-->>p30: TaskRoutingAssessmentCommand.model_validate(payload)
```

> Call sequence diagram shows 30 of 780 interactions; 750 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 223 (222 omitted); unresolved 1 of 308 (307 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/config.py:get_settings` | 4 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/maintenance.py:enforce_mcp_access` | 3 | [backend/app/maintenance.py](../modules/app_maintenance.md) | internal | 2 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 6 | - | external | 4 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 6 | - | unresolved | 3 |
| `backend/app/mcp_server.py:_agent_context` | 15 | [backend/app/mcp_server.py](../modules/mcp_server.md) | internal | 4 |
| `backend/app/mcp_server.py:_current_agent_key` | 16 | - | unresolved | 1 |
| `backend/app/mcp_server.py:_current_agent_key` | 16 | - | external | 1 |
| `backend/app/mcp_server.py:_open_db_session` | 20 | - | unresolved | 1 |
> Omission summary shows 8 of 253 groups; 245 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 250; effect analysis evaluated: 187, partial: 6, unavailable: 57. Counts include steps omitted from the displayed trace.

Collector observations for 193 source steps with known totals: observed: 940, emitted: 895, omitted: 45. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_create_task_routing_assessment` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_tool_call` | `available` | `partial` | `available` | `22` | `13` | `9` |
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
    s1["1. agent_create_task_routing_assessment"]
    s2["2. _tool_call"]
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
    s1 -->|"_tool_call('planning:write', ...)"| s2
    s2 -->|"enforce_mcp_access(required_scope)"| s3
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
| `agent_create_task_routing_assessment` | `task_id: int`, `payload: dict[str, Any]`, `idempotency_key: str`, `rationale: str`, `correlation_id: str` | - | - | `...` |
| `_tool_call` | `required_scope: ScopeRequirement`, `func: Callable[[Any, AgentActor], Any]`, `preview`, `observe` | `ToolError`, `MissingMutationRevision`, `AggregateVersionConflict`, `HierarchyScopeError`, `PlanningConflict`, `AuthorityError`, `MCPAuthError`, `MaintenanceModeError` | - | `...` |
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
| agent_create_task_routing_assessment | _tool_call | 795 | `_tool_call('planning:write', ...)` |
| _tool_call | enforce_mcp_access | 454 | `enforce_mcp_access(required_scope)` |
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
| step_limit | `agent_create_task_routing_assessment` | `first 12 steps` | 0 |
| truncated_flow | `agent_create_task_routing_assessment` | `depth limit` | 0 |

## Behavior

This flow starts at `agent_create_task_routing_assessment` and is classified as `mcp`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
