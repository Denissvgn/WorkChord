# preview_prerequisite_policy

**Entry point:** `preview_prerequisite_policy` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), and 17 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [iteration_service](../modules/iteration_service.md)
- [iterations](../modules/iterations.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [not_found](../modules/not_found.md)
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
    participant p9 as awaiting_merge_approval
    participant p10 as DeliveryDependencyService._merge_evidence
    participant p11 as DeliveryDependencyService._hold
    participant p12 as has_current_acceptance
    participant p13 as _current
    participant p14 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p15 as delivering_leaves
    participant p16 as worker_submission_receipt
    participant p17 as parse_github_url
    participant p18 as GitHubReconciliationService._pull_links
    participant p19 as current_link_observation
    participant p20 as stale_reasons
    participant p21 as ExternalLinkService.iter_task_pull_links
    participant p22 as acceptance_exists
    participant p23 as _commit
    participant p24 as candidate_version
    participant p25 as current_window
    participant p26 as current_submission
    participant p27 as _approved_delivery
    participant p28 as qualifying_acceptance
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
    p2->>p9: awaiting_merge_approval
    p2->>p10: DeliveryDependencyService._merge_evidence
    p2->>p11: DeliveryDependencyService._hold
    p7->>p12: has_current_acceptance
    p9->>p13: _current
    p9->>p14: start_eligible (backend/app/services/accepted_prerequisites.py)
    p7->>p15: delivering_leaves
    p8->>p16: worker_submission_receipt
    p8->>p17: parse_github_url
    p8->>p18: GitHubReconciliationService._pull_links
    p8->>p19: current_link_observation
    p13->>p20: stale_reasons
    p18->>p21: ExternalLinkService.iter_task_pull_links
    p12->>p22: acceptance_exists
    p17->>p23: _commit
    p16->>p24: candidate_version
    p24->>p25: current_window
    p20->>p26: current_submission
    p20->>p27: _approved_delivery
    p22->>p28: qualifying_acceptance
    p0-->>p29: HTTPException(status_code=404, detail='Iteration not found')
    p0-->>p30: (…).all (backend/app/routers/itera…eview_prerequisite_policy)
```

> Call sequence diagram shows 30 of 370 interactions; 340 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 82 (81 omitted); unresolved 1 of 201 (200 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 2 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 2 | - | external | 3 |
| `backend/app/authority.py:require_project` | 13 | - | unresolved | 3 |
| `backend/app/config.py:get_settings` | 15 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 13 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/routers/iterations.py:preview_prerequisite_policy` | 1 | - | unresolved | 5 |
| `backend/app/routers/iterations.py:preview_prerequisite_policy` | 1 | - | external | 3 |
| `backend/app/services/delivery_dependency_service.py:DeliveryDependencyService.projection` | 31 | - | unresolved | 24 |
> Omission summary shows 8 of 87 groups; 79 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 88; effect analysis evaluated: 71, partial: 1, unavailable: 16. Counts include steps omitted from the displayed trace.

Collector observations for 72 source steps with known totals: observed: 369, emitted: 363, omitted: 6. Unavailable totals are excluded.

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
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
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
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_prerequisite_policy | IterationService.get_by_id | 192 | `IterationService(db).get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 360 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 360 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 362 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 363 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 368 | `result.scalar_one_or_none(data not statically known)` |
| preview_prerequisite_policy | IterationService | 192 | `IterationService(db)` |
| preview_prerequisite_policy | HTTPException | 194 | `HTTPException(status_code=404, detail='Iteration not found')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 359 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 360 |
| external_call | `IterationService.get_by_id` | `select` | 360 |
| external_call | `IterationService.get_by_id` | `selectinload` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 363 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 368 |
| external_call | `preview_prerequisite_policy` | `HTTPException` | 194 |
| step_limit | `preview_prerequisite_policy` | `first 12 steps` | 0 |
| truncated_flow | `preview_prerequisite_policy` | `depth limit` | 0 |

## Behavior

This flow starts at `preview_prerequisite_policy` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
