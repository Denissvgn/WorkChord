# task_detail

**Entry point:** `task_detail` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_readiness](../modules/agent_readiness.md), [agent_work_service](../modules/agent_work_service.md), and 37 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_readiness](../modules/agent_readiness.md)
- [agent_work_service](../modules/agent_work_service.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [merge_approval](../modules/merge_approval.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [not_found](../modules/not_found.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_work](../modules/retained_work.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_detail](../modules/task_detail.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_display_state](../modules/task_display_state.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [task_service](../modules/task_service.md)
- [team_eligibility](../modules/team_eligibility.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_detail
    participant p1 as TaskDetailService.detail
    participant p2 as domain_result
    participant p3 as TaskDetailService
    participant p4 as require_project
    participant p5 as TaskService.load_owner_names
    participant p6 as TaskService.task_to_response
    participant p7 as TaskDetailService._policy_flags
    participant p8 as routing_check_on_read
    participant p9 as merge_hold
    participant p10 as receipt
    participant p11 as awaiting_merge_approval
    participant p12 as acceptance_flags
    participant p13 as annotate (backend/app/services/delivery_evidence.py)
    participant p14 as annotate (backend/app/services/task_approval_service.py)
    participant p15 as TaskDetailService.page
    participant p16 as TaskDetailService.references
    participant p17 as postponement_record
    participant p18 as TaskApprovalService.read
    participant p19 as current_submission
    participant p20 as stale_reasons
    participant p21 as _current
    participant p22 as get_settings
    participant p23 as GitHubReconciliationService._pull_links
    participant p24 as waits_for
    participant p25 as _stale_next_step
    participant p26 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p27 as _hold
    participant p28 as displayed_state_expression
    participant p29 as HTTPException
    participant p30 as self.db.scalar (backend/app/services/task…:TaskDetailService.detail)
    p0->>p1: TaskDetailService.detail
    p0->>p2: domain_result
    p0->>p3: TaskDetailService
    p1->>p4: require_project
    p1->>p5: TaskService.load_owner_names
    p1->>p6: TaskService.task_to_response
    p1->>p7: TaskDetailService._policy_flags
    p1->>p8: routing_check_on_read
    p1->>p9: merge_hold
    p1->>p10: receipt
    p1->>p11: awaiting_merge_approval
    p1->>p12: acceptance_flags
    p1->>p13: annotate (backend/app/services/delivery_evidence.py)
    p1->>p14: annotate (backend/app/services/task_approval_service.py)
    p1->>p15: TaskDetailService.page
    p1->>p16: TaskDetailService.references
    p1->>p17: postponement_record
    p1->>p18: TaskApprovalService.read
    p9->>p19: current_submission
    p10->>p20: stale_reasons
    p11->>p21: _current
    p4->>p22: get_settings
    p9->>p23: GitHubReconciliationService._pull_links
    p14->>p24: waits_for
    p10->>p25: _stale_next_step
    p11->>p26: start_eligible (backend/app/services/accepted_prerequisites.py)
    p9->>p27: _hold
    p16->>p28: displayed_state_expression
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar (backend/app/services/task…:TaskDetailService.detail)(...)
```

> Call sequence diagram shows 30 of 1183 interactions; 1153 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 283 (282 omitted); unresolved 1 of 592 (591 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/task_detail_service.py:TaskDetailService.detail` | 16 | - | unresolved | 15 |
| `backend/app/services/task_detail_service.py:TaskDetailService.detail` | 16 | - | external | 14 |
| `backend/app/authority.py:require_project` | 28 | - | unresolved | 3 |
| `backend/app/config.py:get_settings` | 30 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 28 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/task_service.py:TaskService.load_owner_names` | 36 | [backend/app/authority.py](../modules/app_authority.md) | internal | 3 |
> Omission summary shows 8 of 325 groups; 317 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 309; effect analysis evaluated: 252, partial: 3, unavailable: 54. Counts include steps omitted from the displayed trace.

Collector observations for 255 source steps with known totals: observed: 1294, emitted: 1272, omitted: 22. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_detail` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
    s1["1. task_detail"]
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
| `task_detail` | `task_id: int`, `db: DB`, `limit: int`, `children_after_id: int`, `dependencies_after_id: int` | - | - | `...` |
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
| task_detail | domain_result | 251 | `domain_result(...)` |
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
| step_limit | `task_detail` | `first 12 steps` | 0 |
| truncated_flow | `task_detail` | `depth limit` | 0 |

## Behavior

This flow starts at `task_detail` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

References include project/backlog context and current attributed acceptance; their bounded context is not sufficient for agent dispatch.
