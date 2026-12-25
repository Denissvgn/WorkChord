# agent_list_recovery_tasks

**Entry point:** `agent_list_recovery_tasks` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_model_catalog_service](../modules/agent_model_catalog_service.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 37 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_model_catalog_service](../modules/agent_model_catalog_service.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [app_project_access](../modules/app_project_access.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [live_attempt](../modules/live_attempt.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [mcp_server](../modules/mcp_server.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [query_limits](../modules/query_limits.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [retained_work](../modules/retained_work.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as agent_list_recovery_tasks
    participant p1 as _tool_call
    participant p2 as list_agent_recovery_tasks
    participant p3 as enforce_mcp_access
    participant p4 as _agent_context
    participant p5 as AgentWorkService.list_recovery_tasks
    participant p6 as db_project_access_notice
    participant p7 as _structured_tool_error
    participant p8 as get_settings
    participant p9 as project_access_notice
    participant p10 as AgentWorkService._require_any_scope
    participant p11 as command_transaction
    participant p12 as _authenticate_agent_key
    participant p13 as _require_scope_requirement
    participant p14 as IdentityService.actor_context
    participant p15 as begin_pm_command
    participant p16 as observe_pm_harness
    participant p17 as AgentWorkService.latest_recovery_events
    participant p18 as AgentWorkService._validate_assignment_actor
    participant p19 as AgentWorkService.recovery_signal
    participant p20 as AgentWorkService._healthy_execution
    participant p21 as AgentWorkService.assignment_response
    participant p22 as AgentWorkService.run_response
    participant p23 as AgentWorkService._paginate_single_collection
    participant p24 as retained_work
    participant p25 as AgentWorkService.policy_ancestry
    participant p26 as with_next_step
    participant p27 as require_scope
    participant p28 as lock_planning
    participant p29 as ToolError
    participant p30 as result.model_dump
    p0->>p1: _tool_call
    p0->>p2: list_agent_recovery_tasks
    p1->>p3: enforce_mcp_access
    p1->>p4: _agent_context
    p2->>p5: AgentWorkService.list_recovery_tasks
    p1->>p6: db_project_access_notice
    p1->>p7: _structured_tool_error
    p3->>p8: get_settings
    p6->>p9: project_access_notice
    p5->>p10: AgentWorkService._require_any_scope
    p4->>p11: command_transaction
    p4->>p12: _authenticate_agent_key
    p4->>p13: _require_scope_requirement
    p4->>p14: IdentityService.actor_context
    p4->>p15: begin_pm_command
    p4->>p16: observe_pm_harness
    p5->>p17: AgentWorkService.latest_recovery_events
    p5->>p18: AgentWorkService._validate_assignment_actor
    p5->>p19: AgentWorkService.recovery_signal
    p5->>p20: AgentWorkService._healthy_execution
    p5->>p21: AgentWorkService.assignment_response
    p5->>p22: AgentWorkService.run_response
    p5->>p23: AgentWorkService._paginate_single_collection
    p5->>p24: retained_work
    p5->>p25: AgentWorkService.policy_ancestry
    p9->>p26: with_next_step
    p13->>p27: require_scope
    p15->>p28: lock_planning
    p1-->>p29: ToolError(_structured_tool_error(...))
    p2-->>p30: result.model_dump(mode='json')
```

> Call sequence diagram shows 30 of 983 interactions; 953 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 236 (235 omitted); unresolved 1 of 493 (492 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 257 groups; 249 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 255; effect analysis evaluated: 199, partial: 7, unavailable: 49. Counts include steps omitted from the displayed trace.

Collector observations for 206 source steps with known totals: observed: 1084, emitted: 1005, omitted: 79. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_list_recovery_tasks` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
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
    s1["1. agent_list_recovery_tasks"]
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
    s1 -->|"_tool_call('recovery:read', ...)"| s2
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
| `agent_list_recovery_tasks` | `limit: int`, `cursor: Optional[str]` | - | - | `...` |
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
| agent_list_recovery_tasks | _tool_call | 1330 | `_tool_call('recovery:read', ...)` |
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
| step_limit | `agent_list_recovery_tasks` | `first 12 steps` | 0 |
| truncated_flow | `agent_list_recovery_tasks` | `depth limit` | 0 |

## Behavior

The recovery list can show a PM-held `rework_handoff` for an active task whose latest lifecycle event is a rejection when it has no claim, running run, or accepted execution assignment. A queued handoff reports current start blockers. If no replacement is queued and the original handoff is absent, the entry reports the verdict’s saved stop reasons or `rework_assignment_missing`.

A rejection qualifies for a recovery handoff only if the verdict records an issued rework assignment or saved stop reasons.
