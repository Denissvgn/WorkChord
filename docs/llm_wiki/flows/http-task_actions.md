# task_actions

**Entry point:** `task_actions` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_planning_service](../modules/agent_planning_service.md), [agent_routing_policy](../modules/agent_routing_policy.md), [agent_routing_rollout](../modules/agent_routing_rollout.md), and 42 more

**Complete modules touched:**

- [agent_planning_service](../modules/agent_planning_service.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_routing_rollout](../modules/agent_routing_rollout.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_team_setup](../modules/agent_team_setup.md)
- [agent_team_setup_service](../modules/agent_team_setup_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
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
- [identity_service](../modules/identity_service.md)
- [language_service](../modules/language_service.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [models_identity](../modules/models_identity.md)
- [planning_window_reconciliation](../modules/planning_window_reconciliation.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_task_domain](../modules/schemas_task_domain.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [snapshot_service](../modules/snapshot_service.md)
- [sql_semantics](../modules/sql_semantics.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [task_service](../modules/task_service.md)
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
    participant p7 as TaskRootBlockerService.root_blocker
    participant p8 as replaced_by
    participant p9 as replacing
    participant p10 as TaskBriefService.require_review
    participant p11 as TaskDomainService._hold_for_merge_availability
    participant p12 as postponement_actions
    participant p13 as AgentWorkService._start_blockers
    participant p14 as provenance_blockers
    participant p15 as next_step_for
    participant p16 as resolve_runtime_ui_language
    participant p17 as window_authority_matches
    participant p18 as require_provenance_recorder
    participant p19 as DeliveryDependencyService.projection
    participant p20 as require_acceptable
    participant p21 as different_publisher_required
    participant p22 as TaskRootBlockerService._walk
    participant p23 as recovery_attestation_hint
    participant p24 as ManualProvenanceService._require_no_recorded_execution
    participant p25 as AgentWorkService._resolve_rework_mode
    participant p26 as AgentWorkService._supervised_handoff
    participant p27 as acting_reviewer_contributed
    participant p28 as AgentWorkService._selection_pending
    participant p29 as HTTPException
    participant p30 as exc.detail
    p0->>p1: TaskDomainService.allowed_actions
    p0->>p2: domain_result
    p0->>p3: TaskDomainService
    p1->>p4: TaskDomainService._policy_task
    p1->>p5: DeliveryDependencyService.ready
    p1->>p6: action_projection
    p1->>p7: TaskRootBlockerService.root_blocker
    p1->>p8: replaced_by
    p1->>p9: replacing
    p1->>p10: TaskBriefService.require_review
    p1->>p11: TaskDomainService._hold_for_merge_availability
    p1->>p12: postponement_actions
    p1->>p13: AgentWorkService._start_blockers
    p1->>p14: provenance_blockers
    p1->>p15: next_step_for
    p7->>p16: resolve_runtime_ui_language
    p13->>p17: window_authority_matches
    p14->>p18: require_provenance_recorder
    p5->>p19: DeliveryDependencyService.projection
    p10->>p20: require_acceptable
    p10->>p21: different_publisher_required
    p7->>p22: TaskRootBlockerService._walk
    p13->>p23: recovery_attestation_hint
    p14->>p24: ManualProvenanceService._require_no_recorded_execution
    p13->>p25: AgentWorkService._resolve_rework_mode
    p13->>p26: AgentWorkService._supervised_handoff
    p10->>p27: acting_reviewer_contributed
    p13->>p28: AgentWorkService._selection_pending
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p2-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 1836 interactions; 1806 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 468 (467 omitted); unresolved 1 of 925 (924 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 5 |
| `backend/app/services/task_domain_service.py:TaskDomainService._policy_task` | 11 | - | unresolved | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService._policy_task` | 11 | [backend/app/commands.py](../modules/commands.md) | internal | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService.allowed_actions` | 10 | - | external | 19 |
| `backend/app/services/task_domain_service.py:TaskDomainService.allowed_actions` | 10 | [backend/app/services/task_domain_service.py](../modules/task_domain_service.md) | internal | 1 |
| `backend/app/services/task_domain_service.py:TaskDomainService.ownership` | 15 | - | unresolved | 11 |
| `backend/app/services/task_domain_service.py:TaskDomainService.ownership` | 15 | - | external | 4 |
| `backend/app/services/task_domain_service.py:TaskDomainService.allowed_actions` | 10 | - | unresolved | 31 |
> Omission summary shows 8 of 362 groups; 354 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 444; effect analysis evaluated: 346, partial: 13, unavailable: 85. Counts include steps omitted from the displayed trace.

Collector observations for 359 source steps with known totals: observed: 2140, emitted: 2050, omitted: 90. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_actions` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskDomainService.allowed_actions` | `available` | `partial` | `available` | `30` | `25` | `5` |
| `TaskDomainService._policy_task` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `self.tasks.get_by_id (backend/app/services/task…omainService._policy_task)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_actions"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. str (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. HTTPException"]
    s8["8. str (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. HTTPException"]
    s10["10. TaskDomainService.allowed_actions"]
    s11["11. TaskDomainService._policy_task"]
    s12["12. self.tasks.get_by_id (backend/app/services/task…omainService._policy_task)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(404, detail=str(...))" .-> s5
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s6
    s2 -. "HTTPException(422, detail=[...])" .-> s7
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s8
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s9
    s1 -->|"TaskDomainService.allowed_actions(task_id, root_blocker=True)"| s10
    s10 -->|"TaskDomainService._policy_task(task_id)"| s11
    s11 -. "self.tasks.get_by_id (backend/app/services/task…omainService._policy_task)(task_id)" .-> s12
    b0["mutation actions.append"]
    s10 -. "mutation actions.append" .-> b0
    b1["mutation actions.append"]
    s10 -. "mutation actions.append" .-> b1
    b2["mutation progress_blockers.append"]
    s10 -. "mutation progress_blockers.append" .-> b2
    b3["mutation progress_blockers.append"]
    s10 -. "mutation progress_blockers.append" .-> b3
    b4["mutation progress_blockers.append"]
    s10 -. "mutation progress_blockers.append" .-> b4
    b5["mutation actions.append"]
    s10 -. "mutation actions.append" .-> b5
    b6["mutation actions.extend"]
    s10 -. "mutation actions.extend" .-> b6
    b7["mutation start_codes.append"]
    s10 -. "mutation start_codes.append" .-> b7
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s10 "../modules/task_domain_service.md"
    click s11 "../modules/task_domain_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
    class b4 boundary
    class b5 boundary
    class b6 boundary
    class b7 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_actions` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `TaskDomainService.allowed_actions` | `task_id`, `root_blocker` | `self.db`, `self.db`, `DeliveryMergePending`, `AuthorityError`, `AuthorityError`, `self.db` | `blocker[...]`, `reopen[...]`, `cancel[...]`, `accept_action[...]`, `availability[...]`, `availability[...]`, `availability[...]`, `availability[...]` | `TaskActionsResponse(...)` |
| `TaskDomainService._policy_task` | `task_id` | - | - | `...` |
| `self.tasks.get_by_id (backend/app/services/task…omainService._policy_task)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_actions | domain_result | 239 | `domain_result(...)` |
| domain_result | HTTPException | 56 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 56 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 58 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 58 | `str(exc)` |
| domain_result | HTTPException | 60 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 60 | `str(exc)` |
| domain_result | HTTPException | 62 | `HTTPException(404, detail='Task not found or inaccessible')` |
| task_actions | TaskDomainService.allowed_actions | 239 | `TaskDomainService(db).allowed_actions(task_id, root_blocker=True)` |
| TaskDomainService.allowed_actions | TaskDomainService._policy_task | 233 | `self._policy_task(task_id)` |
| TaskDomainService._policy_task | self.tasks.get_by_id (backend/app/services/task…omainService._policy_task) | 228 | `self.tasks.get_by_id(task_id)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `actions.append` | `TaskDomainService.allowed_actions` | 283 |
| mutation | `actions.append` | `TaskDomainService.allowed_actions` | 284 |
| mutation | `progress_blockers.append` | `TaskDomainService.allowed_actions` | 287 |
| mutation | `progress_blockers.append` | `TaskDomainService.allowed_actions` | 289 |
| mutation | `progress_blockers.append` | `TaskDomainService.allowed_actions` | 291 |
| mutation | `actions.append` | `TaskDomainService.allowed_actions` | 292 |
| mutation | `actions.extend` | `TaskDomainService.allowed_actions` | 296 |
| mutation | `start_codes.append` | `TaskDomainService.allowed_actions` | 304 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 56 |
| unresolved_call | `domain_result` | `exc.detail` | 56 |
| external_call | `domain_result` | `HTTPException` | 58 |
| external_call | `domain_result` | `HTTPException` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `TaskDomainService._policy_task` | `self.tasks.get_by_id` | 228 |
| step_limit | `task_actions` | `first 12 steps` | 0 |
| truncated_flow | `task_actions` | `depth limit` | 0 |

## Behavior

This flow starts at `task_actions` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
