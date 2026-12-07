# list_delivery_dependencies

**Entry point:** `list_delivery_dependencies` (`http`)
**Source:** [delivery_dependencies](../modules/delivery_dependencies.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [authority](../modules/authority.md), [config](../modules/config.md), [delivery_dependencies](../modules/delivery_dependencies.md), and 15 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [delivery_dependencies](../modules/delivery_dependencies.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_delivery_dependencies
    participant p1 as DeliveryDependencyService.projection
    participant p2 as domain_result
    participant p3 as DeliveryDependencyService
    participant p4 as require_project
    participant p5 as DeliveryDependencyService._accepted
    participant p6 as DeliveryDependencyService.strict_delivery_evidence
    participant p7 as awaiting_merge_approval
    participant p8 as DeliveryDependencyService._merge_evidence
    participant p9 as DeliveryDependencyService._hold
    participant p10 as has_current_acceptance
    participant p11 as _current
    participant p12 as get_settings
    participant p13 as delivering_leaves
    participant p14 as worker_submission_receipt
    participant p15 as parse_github_url
    participant p16 as GitHubReconciliationService._pull_links
    participant p17 as current_link_observation
    participant p18 as stale_reasons
    participant p19 as ExternalLinkService.iter_task_pull_links
    participant p20 as acceptance_exists
    participant p21 as _commit
    participant p22 as candidate_version
    participant p23 as current_window
    participant p24 as current_submission
    participant p25 as qualifying_acceptance
    participant p26 as pull_request_key
    participant p27 as DeliveryDependency
    participant p28 as reopen_step
    participant p29 as HTTPException
    participant p30 as self.db.scalar (backend/app/services/deli…endencyService.projection)
    p0->>p1: DeliveryDependencyService.projection
    p0->>p2: domain_result
    p0->>p3: DeliveryDependencyService
    p1->>p4: require_project
    p1->>p5: DeliveryDependencyService._accepted
    p1->>p6: DeliveryDependencyService.strict_delivery_evidence
    p1->>p7: awaiting_merge_approval
    p1->>p8: DeliveryDependencyService._merge_evidence
    p1->>p9: DeliveryDependencyService._hold
    p5->>p10: has_current_acceptance
    p7->>p11: _current
    p4->>p12: get_settings
    p5->>p13: delivering_leaves
    p6->>p14: worker_submission_receipt
    p6->>p15: parse_github_url
    p6->>p16: GitHubReconciliationService._pull_links
    p6->>p17: current_link_observation
    p11->>p18: stale_reasons
    p16->>p19: ExternalLinkService.iter_task_pull_links
    p10->>p20: acceptance_exists
    p15->>p21: _commit
    p14->>p22: candidate_version
    p22->>p23: current_window
    p18->>p24: current_submission
    p20->>p25: qualifying_acceptance
    p19->>p26: pull_request_key
    p1->>p27: DeliveryDependency
    p1->>p28: reopen_step
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar (backend/app/services/deli…endencyService.projection)(...)
```

> Call sequence diagram shows 30 of 354 interactions; 324 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 85 (84 omitted); unresolved 1 of 191 (190 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 2 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 6 |
| `backend/app/services/delivery_dependency_service.py:DeliveryDependencyService.projection` | 12 | - | unresolved | 23 |
| `backend/app/services/delivery_dependency_service.py:DeliveryDependencyService.projection` | 12 | - | external | 7 |
| `backend/app/authority.py:require_project` | 17 | - | unresolved | 2 |
| `backend/app/config.py:get_settings` | 19 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 17 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/services/task_review_projection.py:has_current_acceptance` | 46 | - | external | 2 |
> Omission summary shows 8 of 77 groups; 69 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 79; effect analysis evaluated: 59, partial: 1, unavailable: 19. Counts include steps omitted from the displayed trace.

Collector observations for 60 source steps with known totals: observed: 332, emitted: 326, omitted: 6. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_delivery_dependencies` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `DeliveryDependencyService.projection` | `available` | `evaluated` | `available` | `23` | `23` | `0` |

```mermaid
flowchart LR
    s1["1. list_delivery_dependencies"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. DeliveryDependencyService.projection"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(404, detail=str(...))" .-> s7
    s2 -. "str(exc)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s11
    s1 -->|"DeliveryDependencyService.projection(task_id)"| s12
    b0["mutation result.append"]
    s12 -. "mutation result.append" .-> b0
    b1["mutation entry.update"]
    s12 -. "mutation entry.update" .-> b1
    b2["mutation result.append"]
    s12 -. "mutation result.append" .-> b2
    b3["mutation entry.update"]
    s12 -. "mutation entry.update" .-> b3
    b4["mutation result.append"]
    s12 -. "mutation result.append" .-> b4
    b5["mutation entry.update"]
    s12 -. "mutation entry.update" .-> b5
    b6["mutation entry.update"]
    s12 -. "mutation entry.update" .-> b6
    b7["mutation result.append"]
    s12 -. "mutation result.append" .-> b7
    click s1 "../modules/delivery_dependencies.md"
    click s2 "../modules/routers_task_domain.md"
    click s12 "../modules/delivery_dependency_service.md"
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
| `list_delivery_dependencies` | `task_id: int`, `db: DeliveryDatabase` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `DeliveryDependencyService.projection` | `task_id`, `proposed_policy`, `for_acceptance` | `Task`, `self.db`, `Iteration`, `Task`, `ProjectMilestone`, `self.db` | `entry[...]`, `entry[...]`, `entry[...]`, `entry[...]`, `entry[...]` | `result` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_delivery_dependencies | domain_result | 19 | `domain_result(...)` |
| domain_result | HTTPException | 59 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 59 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 61 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 61 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 63 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 63 | `str(exc)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=[...])` |
| domain_result | str | 65 | `str(exc)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail='Task not found or inaccessible')` |
| list_delivery_dependencies | DeliveryDependencyService.projection | 19 | `DeliveryDependencyService(db).projection(task_id)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `result.append` | `DeliveryDependencyService.projection` | 119 |
| mutation | `entry.update` | `DeliveryDependencyService.projection` | 126 |
| mutation | `result.append` | `DeliveryDependencyService.projection` | 129 |
| mutation | `entry.update` | `DeliveryDependencyService.projection` | 134 |
| mutation | `result.append` | `DeliveryDependencyService.projection` | 135 |
| mutation | `entry.update` | `DeliveryDependencyService.projection` | 143 |
| mutation | `entry.update` | `DeliveryDependencyService.projection` | 152 |
| mutation | `result.append` | `DeliveryDependencyService.projection` | 158 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 59 |
| unresolved_call | `domain_result` | `exc.detail` | 59 |
| external_call | `domain_result` | `HTTPException` | 61 |
| unresolved_call | `domain_result` | `exc.detail` | 61 |
| external_call | `domain_result` | `HTTPException` | 63 |
| external_call | `domain_result` | `HTTPException` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| step_limit | `list_delivery_dependencies` | `first 12 steps` | 0 |
| truncated_flow | `list_delivery_dependencies` | `depth limit` | 0 |

## Behavior

Shows current delivery readiness for an authorized task. A target must have current attributed acceptance; hidden or missing targets expose a generic unavailable blocker without target identity or status.
