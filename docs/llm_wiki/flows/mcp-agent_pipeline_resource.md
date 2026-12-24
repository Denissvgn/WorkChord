# agent_pipeline_resource

**Entry point:** `agent_pipeline_resource` (`mcp`)
**Source:** [mcp_server](../modules/mcp_server.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_readiness](../modules/agent_readiness.md), [agent_service](../modules/agent_service.md), and 36 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_readiness](../modules/agent_readiness.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [app_project_access](../modules/app_project_access.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [discussion_service](../modules/discussion_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [identity_service](../modules/identity_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [mcp_server](../modules/mcp_server.md)
- [models_identity](../modules/models_identity.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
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
    participant p0 as agent_pipeline_resource
    participant p1 as _json_resource
    participant p2 as get_agent_pipeline
    participant p3 as _tool_call
    participant p4 as AgentService.get_pipeline
    participant p5 as enforce_mcp_access
    participant p6 as PipelineReadService.legacy
    participant p7 as _agent_context
    participant p8 as db_project_access_notice
    participant p9 as _structured_tool_error
    participant p10 as get_settings
    participant p11 as project_access_notice
    participant p12 as command_transaction
    participant p13 as _authenticate_agent_key
    participant p14 as _require_scope_requirement
    participant p15 as IdentityService.actor_context
    participant p16 as PipelineReadService._eligible
    participant p17 as begin_pm_command
    participant p18 as PipelineReadService._classify
    participant p19 as observe_pm_harness
    participant p20 as PipelineReadService._responses
    participant p21 as with_next_step
    participant p22 as require_scope
    participant p23 as lock_planning
    participant p24 as AgentWorkService.policy_ancestry
    participant p25 as AgentService.authenticate
    participant p26 as require_quota_report_scope
    participant p27 as lock_pm_team
    participant p28 as process_reactivation_checks
    participant p29 as json.dumps (backend/app/mcp_server.py:_json_resource)
    participant p30 as task.model_dump
    p0->>p1: _json_resource
    p0->>p2: get_agent_pipeline
    p1->>p3: _tool_call
    p2->>p4: AgentService.get_pipeline
    p3->>p5: enforce_mcp_access
    p4->>p6: PipelineReadService.legacy
    p3->>p7: _agent_context
    p3->>p8: db_project_access_notice
    p3->>p9: _structured_tool_error
    p5->>p10: get_settings
    p8->>p11: project_access_notice
    p7->>p12: command_transaction
    p7->>p13: _authenticate_agent_key
    p7->>p14: _require_scope_requirement
    p7->>p15: IdentityService.actor_context
    p6->>p16: PipelineReadService._eligible
    p7->>p17: begin_pm_command
    p6->>p18: PipelineReadService._classify
    p7->>p19: observe_pm_harness
    p6->>p20: PipelineReadService._responses
    p11->>p21: with_next_step
    p14->>p22: require_scope
    p17->>p23: lock_planning
    p18->>p24: AgentWorkService.policy_ancestry
    p13->>p25: AgentService.authenticate
    p14->>p26: require_quota_report_scope
    p17->>p27: lock_pm_team
    p12->>p28: process_reactivation_checks
    p1-->>p29: json.dumps (backend/app/mcp_server.py:_json_resource)(value, ensure_ascii=False, default=str)
    p2-->>p30: task.model_dump(mode='json')
```

> Call sequence diagram shows 30 of 621 interactions; 591 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 147 (146 omitted); unresolved 1 of 273 (272 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/config.py:get_settings` | 5 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/maintenance.py:enforce_mcp_access` | 4 | [backend/app/maintenance.py](../modules/app_maintenance.md) | internal | 2 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 7 | - | external | 4 |
| `backend/app/maintenance.py:scope_requirement_is_mutating` | 7 | - | unresolved | 3 |
| `backend/app/mcp_server.py:_agent_context` | 16 | [backend/app/mcp_server.py](../modules/mcp_server.md) | internal | 4 |
| `backend/app/mcp_server.py:_current_agent_key` | 17 | - | unresolved | 1 |
| `backend/app/mcp_server.py:_current_agent_key` | 17 | - | external | 1 |
| `backend/app/mcp_server.py:_open_db_session` | 21 | - | unresolved | 1 |
> Omission summary shows 8 of 172 groups; 164 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 202; effect analysis evaluated: 163, partial: 5, unavailable: 34. Counts include steps omitted from the displayed trace.

Collector observations for 168 source steps with known totals: observed: 923, emitted: 866, omitted: 57. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `agent_pipeline_resource` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `_json_resource` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `_tool_call` | `available` | `partial` | `available` | `22` | `13` | `9` |
| `enforce_mcp_access` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `scope_requirement_is_mutating` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `tuple` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `scope.endswith` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. agent_pipeline_resource"]
    s2["2. _json_resource"]
    s3["3. _tool_call"]
    s4["4. enforce_mcp_access"]
    s5["5. get_settings"]
    s6["6. Settings"]
    s7["7. scope_requirement_is_mutating"]
    s8["8. isinstance (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s9["9. tuple"]
    s10["10. any (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s11["11. scope.endswith"]
    s12["12. any (backend/app/maintenance.p…e_requirement_is_mutating)"]
    s1 -->|"_json_resource('planning:read', ...)"| s2
    s2 -->|"_tool_call(required_scope, func)"| s3
    s3 -->|"enforce_mcp_access(required_scope)"| s4
    s4 -->|"get_settings(data not statically known)"| s5
    s5 -->|"Settings(data not statically known)"| s6
    s4 -->|"scope_requirement_is_mutating(required_scope)"| s7
    s7 -. "isinstance (backend/app/maintenance.p…e_requirement_is_mutating)(required_scope, str)" .-> s8
    s7 -. "tuple(required_scope)" .-> s9
    s7 -. "any (backend/app/maintenance.p…e_requirement_is_mutating)(...)" .-> s10
    s7 -. "scope.endswith(':read')" .-> s11
    s7 -. "any (backend/app/maintenance.p…e_requirement_is_mutating)(...)" .-> s12
    click s1 "../modules/mcp_server.md"
    click s2 "../modules/mcp_server.md"
    click s3 "../modules/mcp_server.md"
    click s4 "../modules/app_maintenance.md"
    click s5 "../modules/config.md"
    click s6 "../modules/config.md"
    click s7 "../modules/app_maintenance.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `agent_pipeline_resource` | - | - | - | `...` |
| `_json_resource` | `required_scope: ScopeRequirement`, `func: Callable[[Any, AgentActor], Any]` | - | - | `json.dumps(...)` |
| `_tool_call` | `required_scope: ScopeRequirement`, `func: Callable[[Any, AgentActor], Any]`, `preview`, `observe` | `ToolError`, `MissingMutationRevision`, `AggregateVersionConflict`, `HierarchyScopeError`, `PlanningConflict`, `AuthorityError`, `MCPAuthError`, `MaintenanceModeError` | - | `...` |
| `enforce_mcp_access` | `required_scope: Any` | - | - | `none` |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `scope_requirement_is_mutating` | `required_scope: Any` | - | - | `False`, `...` |
| `isinstance (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `tuple` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |
| `scope.endswith` | - | - | - | - |
| `any (backend/app/maintenance.p…e_requirement_is_mutating)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| agent_pipeline_resource | _json_resource | 3344 | `_json_resource('planning:read', ...)` |
| _json_resource | _tool_call | 487 | `_tool_call(required_scope, func)` |
| _tool_call | enforce_mcp_access | 454 | `enforce_mcp_access(required_scope)` |
| enforce_mcp_access | get_settings | 112 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| enforce_mcp_access | scope_requirement_is_mutating | 113 | `scope_requirement_is_mutating(required_scope)` |
| scope_requirement_is_mutating | isinstance (backend/app/maintenance.p…e_requirement_is_mutating) | 100 | `isinstance(required_scope, str)` |
| scope_requirement_is_mutating | tuple | 100 | `tuple(required_scope)` |
| scope_requirement_is_mutating | any (backend/app/maintenance.p…e_requirement_is_mutating) | 101 | `any(...)` |
| scope_requirement_is_mutating | scope.endswith | 101 | `scope.endswith(':read')` |
| scope_requirement_is_mutating | any (backend/app/maintenance.p…e_requirement_is_mutating) | 102 | `any(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `scope_requirement_is_mutating` | `isinstance` | 100 |
| external_call | `scope_requirement_is_mutating` | `any` | 101 |
| unresolved_call | `scope_requirement_is_mutating` | `scope.endswith` | 101 |
| external_call | `scope_requirement_is_mutating` | `any` | 102 |
| step_limit | `agent_pipeline_resource` | `first 12 steps` | 0 |
| truncated_flow | `agent_pipeline_resource` | `depth limit` | 0 |

## Behavior

This flow starts at `agent_pipeline_resource` and is classified as `mcp`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
