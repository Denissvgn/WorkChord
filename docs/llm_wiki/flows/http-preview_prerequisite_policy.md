# preview_prerequisite_policy

**Entry point:** `preview_prerequisite_policy` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), and 13 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [iteration_service](../modules/iteration_service.md)
- [iterations](../modules/iterations.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [review_provenance](../modules/review_provenance.md)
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
    participant p0 as preview_prerequisite_policy
    participant p1 as require_project
    participant p2 as DeliveryDependencyService.projection
    participant p3 as IterationService.get_by_id
    participant p4 as IterationService
    participant p5 as DeliveryDependencyService
    participant p6 as get_settings
    participant p7 as DeliveryDependencyService._accepted
    participant p8 as DeliveryDependencyService.strict_delivery_evidence
    participant p9 as DeliveryDependencyService._merge_evidence
    participant p10 as has_current_acceptance
    participant p11 as delivering_leaves
    participant p12 as worker_submission_receipt
    participant p13 as parse_github_url
    participant p14 as GitHubReconciliationService._pull_links
    participant p15 as current_link_observation
    participant p16 as ExternalLinkService.iter_task_pull_links
    participant p17 as acceptance_exists
    participant p18 as _commit
    participant p19 as candidate_version
    participant p20 as current_window
    participant p21 as qualifying_acceptance
    participant p22 as pull_request_key
    participant p23 as AuthorityError
    participant p24 as DeliveryDependency
    participant p25 as DeliveryDependencyService._hold
    participant p26 as Settings
    participant p27 as TaskService._task_subtree_ids
    participant p28 as GitHubReconciliationService
    participant p29 as HTTPException
    participant p30 as (…).all (backend/app/routers/itera…eview_prerequisite_policy)
    p0->>p1: require_project
    p0->>p2: DeliveryDependencyService.projection
    p0->>p3: IterationService.get_by_id
    p0->>p4: IterationService
    p0->>p5: DeliveryDependencyService
    p1->>p6: get_settings
    p2->>p7: DeliveryDependencyService._accepted
    p2->>p8: DeliveryDependencyService.strict_delivery_evidence
    p2->>p9: DeliveryDependencyService._merge_evidence
    p7->>p10: has_current_acceptance
    p7->>p11: delivering_leaves
    p8->>p12: worker_submission_receipt
    p8->>p13: parse_github_url
    p8->>p14: GitHubReconciliationService._pull_links
    p8->>p15: current_link_observation
    p14->>p16: ExternalLinkService.iter_task_pull_links
    p10->>p17: acceptance_exists
    p13->>p18: _commit
    p12->>p19: candidate_version
    p19->>p20: current_window
    p17->>p21: qualifying_acceptance
    p16->>p22: pull_request_key
    p1->>p23: AuthorityError
    p2->>p24: DeliveryDependency
    p2->>p25: DeliveryDependencyService._hold
    p6->>p26: Settings
    p7->>p27: TaskService._task_subtree_ids
    p9->>p28: GitHubReconciliationService
    p0-->>p29: HTTPException(status_code=404, detail='Iteration not found')
    p0-->>p30: (…).all (backend/app/routers/itera…eview_prerequisite_policy)
```

> Call sequence diagram shows 30 of 324 interactions; 294 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 76 (75 omitted); unresolved 1 of 181 (180 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 2 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 2 | - | external | 3 |
| `backend/app/authority.py:require_project` | 13 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 13 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/routers/iterations.py:preview_prerequisite_policy` | 1 | - | unresolved | 5 |
| `backend/app/routers/iterations.py:preview_prerequisite_policy` | 1 | - | external | 3 |
| `backend/app/services/delivery_dependency_service.py:DeliveryDependencyService.projection` | 30 | - | unresolved | 24 |
| `backend/app/services/delivery_dependency_service.py:DeliveryDependencyService.projection` | 30 | - | external | 7 |
> Omission summary shows 8 of 67 groups; 59 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 68; effect analysis evaluated: 47, partial: 1, unavailable: 20. Counts include steps omitted from the displayed trace.

Collector observations for 48 source steps with known totals: observed: 278, emitted: 272, omitted: 6. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_prerequisite_policy` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_prerequisite_policy"]
    s2["2. IterationService.get_by_id"]
    s3["3. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s4["4. select(…).options(…).where(…).execution_options"]
    s5["5. select(…).options(…).where"]
    s6["6. select(…).options"]
    s7["7. select (backend/app/services/iter…terationService.get_by_id)"]
    s8["8. selectinload"]
    s9["9. selectinload"]
    s10["10. result.scalar_one_or_none"]
    s11["11. IterationService"]
    s12["12. HTTPException"]
    s1 -->|"IterationService.get_by_id(iteration_id)"| s2
    s2 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s3
    s2 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s4
    s2 -. "select(…).options(…).where(...)" .-> s5
    s2 -. "select(…).options(selectinload(...), selectinload(...))" .-> s6
    s2 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s7
    s2 -. "selectinload(Iteration.calendar)" .-> s8
    s2 -. "selectinload(Iteration.project)" .-> s9
    s2 -. "result.scalar_one_or_none(data not statically known)" .-> s10
    s1 -->|"IterationService(db)"| s11
    s1 -. "HTTPException(status_code=404, detail='Iteration not found')" .-> s12
    click s1 "../modules/iterations.md"
    click s2 "../modules/iteration_service.md"
    click s11 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_prerequisite_policy` | `iteration_id: int`, `data: IterationCreatePolicy`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `{...}` |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |
| `IterationService` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_prerequisite_policy | IterationService.get_by_id | 188 | `IterationService(db).get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 343 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 344 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 344 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 344 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 344 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 346 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 347 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 352 | `result.scalar_one_or_none(data not statically known)` |
| preview_prerequisite_policy | IterationService | 188 | `IterationService(db)` |
| preview_prerequisite_policy | HTTPException | 190 | `HTTPException(status_code=404, detail='Iteration not found')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 343 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 344 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 344 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 344 |
| external_call | `IterationService.get_by_id` | `select` | 344 |
| external_call | `IterationService.get_by_id` | `selectinload` | 346 |
| external_call | `IterationService.get_by_id` | `selectinload` | 347 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 352 |
| external_call | `preview_prerequisite_policy` | `HTTPException` | 190 |
| step_limit | `preview_prerequisite_policy` | `first 12 steps` | 0 |
| truncated_flow | `preview_prerequisite_policy` | `depth limit` | 0 |

## Behavior

This flow starts at `preview_prerequisite_policy` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
