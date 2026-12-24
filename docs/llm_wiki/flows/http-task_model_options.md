# task_model_options

**Entry point:** `task_model_options` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_dispatchability](../modules/agent_dispatchability.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_service](../modules/agent_routing_service.md), and 36 more

**Complete modules touched:**

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [app_authority](../modules/app_authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [not_found](../modules/not_found.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [review_provenance](../modules/review_provenance.md)
- [review_workload](../modules/review_workload.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_network_access](../modules/schemas_network_access.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [schemas_pm](../modules/schemas_pm.md)
- [schemas_task_model_choice](../modules/schemas_task_model_choice.md)
- [services_network_access](../modules/services_network_access.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_task_model_choice](../modules/services_task_model_choice.md)
- [subscription_learning](../modules/subscription_learning.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_model_options
    participant p1 as TaskModelChoiceService.options
    participant p2 as domain_result
    participant p3 as TaskModelChoiceService
    participant p4 as TaskModelChoiceService._authorize
    participant p5 as require_project
    participant p6 as resolve_project_team
    participant p7 as AgentTeamSetupService.membership_boundary
    participant p8 as check_routing
    participant p9 as requesting_dispatch_team
    participant p10 as profile_dispatchability
    participant p11 as resolve_coverage
    participant p12 as coverage_by_actor
    participant p13 as SupplierLimitService.binding_blockers
    participant p14 as SupplierCapacityService.agent_capacities
    participant p15 as _proposal
    participant p16 as _snapshots
    participant p17 as get_settings
    participant p18 as model_binding_required
    participant p19 as project_policy
    participant p20 as project_ownership
    participant p21 as SupplierLimitService._api_blockers
    participant p22 as teams_required
    participant p23 as AgentTeamSetupService._status_for_topology
    participant p24 as _roster
    participant p25 as _iso_or_none
    participant p26 as project_actors
    participant p27 as SupplierCapacityService._load
    participant p28 as assignee_models
    participant p29 as HTTPException
    participant p30 as exc.detail
    p0->>p1: TaskModelChoiceService.options
    p0->>p2: domain_result
    p0->>p3: TaskModelChoiceService
    p1->>p4: TaskModelChoiceService._authorize
    p1->>p5: require_project
    p1->>p6: resolve_project_team
    p1->>p7: AgentTeamSetupService.membership_boundary
    p1->>p8: check_routing
    p1->>p9: requesting_dispatch_team
    p1->>p10: profile_dispatchability
    p1->>p11: resolve_coverage
    p1->>p12: coverage_by_actor
    p1->>p13: SupplierLimitService.binding_blockers
    p1->>p14: SupplierCapacityService.agent_capacities
    p1->>p15: _proposal
    p11->>p16: _snapshots
    p5->>p17: get_settings
    p10->>p18: model_binding_required
    p8->>p19: project_policy
    p7->>p20: project_ownership
    p13->>p21: SupplierLimitService._api_blockers
    p6->>p22: teams_required
    p7->>p23: AgentTeamSetupService._status_for_topology
    p6->>p24: _roster
    p7->>p25: _iso_or_none
    p8->>p26: project_actors
    p14->>p27: SupplierCapacityService._load
    p8->>p28: assignee_models
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p2-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 1155 interactions; 1125 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 282 (281 omitted); unresolved 1 of 578 (577 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 2 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService._authorize` | 17 | - | unresolved | 1 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService._authorize` | 17 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService.options` | 16 | - | unresolved | 51 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService.options` | 16 | - | external | 12 |
| `backend/app/authority.py:require_project` | 22 | - | unresolved | 3 |
| `backend/app/config.py:get_settings` | 24 | [backend/app/config.py](../modules/config.md) | internal | 1 |
> Omission summary shows 8 of 260 groups; 252 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 296; effect analysis evaluated: 228, partial: 11, unavailable: 57. Counts include steps omitted from the displayed trace.

Collector observations for 239 source steps with known totals: observed: 1288, emitted: 1236, omitted: 52. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_model_options` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_model_options"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException"]
    s12["12. str (backend/app/routers/task_domain.py:domain_result)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_model_options` | `task_id: int`, `db: DB`, `after_binding_id: int` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_model_options | domain_result | 294 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 83 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 75 |
| unresolved_call | `domain_result` | `exc.detail` | 75 |
| external_call | `domain_result` | `HTTPException` | 78 |
| unresolved_call | `domain_result` | `exc.detail` | 78 |
| external_call | `domain_result` | `HTTPException` | 81 |
| external_call | `domain_result` | `HTTPException` | 83 |
| step_limit | `task_model_options` | `first 12 steps` | 0 |
| truncated_flow | `task_model_options` | `depth limit` | 0 |

## Behavior

This flow starts at `task_model_options` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
