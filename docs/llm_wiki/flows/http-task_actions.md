# task_actions

**Entry point:** `task_actions` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_planning_service](../modules/agent_planning_service.md), [agent_readiness](../modules/agent_readiness.md), and 61 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_planning_service](../modules/agent_planning_service.md)
- [agent_readiness](../modules/agent_readiness.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [autonomy_canonical](../modules/autonomy_canonical.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [execution_reconciliation](../modules/execution_reconciliation.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [live_attempt](../modules/live_attempt.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [model_identity](../modules/model_identity.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [models_identity](../modules/models_identity.md)
- [not_found](../modules/not_found.md)
- [owner_acceptance](../modules/owner_acceptance.md)
- [planning_window_reconciliation](../modules/planning_window_reconciliation.md)
- [pm_harness_service](../modules/pm_harness_service.md)
- [pm_ownership_service](../modules/pm_ownership_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [review_workload](../modules/review_workload.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_domain](../modules/schemas_task_domain.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [snapshot_service](../modules/snapshot_service.md)
- [sql_semantics](../modules/sql_semantics.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [task_service](../modules/task_service.md)
- [task_status_service](../modules/task_status_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)
- [url_policy](../modules/url_policy.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_actions
    participant p1 as TaskDomainService.allowed_actions
    participant p2 as domain_result
    participant p3 as TaskDomainService
    participant p4 as TaskDomainService._policy_task
    participant p5 as DeliveryDependencyService.ready
    participant p6 as action_projection
    participant p7 as unmet_approval_gates
    participant p8 as TaskRootBlockerService.root_blocker
    participant p9 as replaced_by
    participant p10 as replacing
    participant p11 as TaskBriefService.require_review
    participant p12 as TaskBriefService.require_held_acceptance
    participant p13 as TaskDomainService._offer_owner_acceptance
    participant p14 as TaskDomainService._hold_for_merge_availability
    participant p15 as postponement_actions
    participant p16 as AgentWorkService._start_blockers
    participant p17 as only_observed_updates
    participant p18 as provenance_blockers
    participant p19 as recorder_blockers
    participant p20 as resolve_runtime_ui_language
    participant p21 as TaskBriefService.held_acceptance_approver
    participant p22 as window_authority_matches
    participant p23 as require_provenance_recorder
    participant p24 as require_approval_recorder
    participant p25 as DeliveryDependencyService.projection
    participant p26 as require_acceptable
    participant p27 as _receipt_task
    participant p28 as unmet_gates
    participant p29 as HTTPException
    participant p30 as exc.detail (backend/app/routers/task_domain.py:domain_result)
    p0->>p1: TaskDomainService.allowed_actions
    p0->>p2: domain_result
    p0->>p3: TaskDomainService
    p1->>p4: TaskDomainService._policy_task
    p1->>p5: DeliveryDependencyService.ready
    p1->>p6: action_projection
    p1->>p7: unmet_approval_gates
    p1->>p8: TaskRootBlockerService.root_blocker
    p1->>p9: replaced_by
    p1->>p10: replacing
    p1->>p11: TaskBriefService.require_review
    p1->>p12: TaskBriefService.require_held_acceptance
    p1->>p13: TaskDomainService._offer_owner_acceptance
    p1->>p14: TaskDomainService._hold_for_merge_availability
    p1->>p15: postponement_actions
    p1->>p16: AgentWorkService._start_blockers
    p1->>p17: only_observed_updates
    p1->>p18: provenance_blockers
    p1->>p19: recorder_blockers
    p8->>p20: resolve_runtime_ui_language
    p12->>p21: TaskBriefService.held_acceptance_approver
    p16->>p22: window_authority_matches
    p18->>p23: require_provenance_recorder
    p19->>p24: require_approval_recorder
    p5->>p25: DeliveryDependencyService.projection
    p11->>p26: require_acceptable
    p17->>p27: _receipt_task
    p7->>p28: unmet_gates
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p2-->>p30: exc.detail (backend/app/routers/task_domain.py:domain_result)
```

> Call sequence diagram shows 30 of 2454 interactions; 2424 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 605 (604 omitted); unresolved 1 of 1194 (1193 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 2 |
| `backend/app/services/task_domain_service.py:TaskDomainService._policy_task` | 17 | - | unresolved | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService._policy_task` | 17 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService.allowed_actions` | 16 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService.allowed_actions` | 16 | [backend/app/services/task_domain_service.py](../modules/task_domain_service.md) | internal | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService.ownership` | 21 | - | unresolved | 11 |
| `backend/app/services/task_domain_service.py:TaskDomainService.ownership` | 21 | - | external | 4 |
> Omission summary shows 8 of 560 groups; 552 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 656; effect analysis evaluated: 539, partial: 19, unavailable: 98. Counts include steps omitted from the displayed trace.

Collector observations for 558 source steps with known totals: observed: 3193, emitted: 3076, omitted: 117. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_actions` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_actions"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail (backend/app/routers/task_domain.py:domain_result)"]
    s5["5. HTTPException"]
    s6["6. exc.detail (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. HTTPException"]
    s8["8. exc.detail (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. HTTPException"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException"]
    s12["12. str (backend/app/routers/task_domain.py:domain_result)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail (backend/app/routers/task_domain.py:domain_result)(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail (backend/app/routers/task_domain.py:domain_result)(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail (backend/app/routers/task_domain.py:domain_result)(data not statically known)" .-> s8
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
| `task_actions` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_actions | domain_result | 295 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail (backend/app/routers/task_domain.py:domain_result) | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail (backend/app/routers/task_domain.py:domain_result) | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail (backend/app/routers/task_domain.py:domain_result) | 78 | `exc.detail(data not statically known)` |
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
| step_limit | `task_actions` | `first 12 steps` | 0 |
| truncated_flow | `task_actions` | `depth limit` | 0 |

## Behavior

This flow starts at `task_actions` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
