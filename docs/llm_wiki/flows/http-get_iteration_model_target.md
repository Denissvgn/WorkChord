# get_iteration_model_target

**Entry point:** `get_iteration_model_target` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [agent_dispatchability](../modules/agent_dispatchability.md), [app_authority](../modules/app_authority.md), [capacity_adjustments](../modules/capacity_adjustments.md), and 14 more

**Complete modules touched:**

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [app_authority](../modules/app_authority.md)
- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [config](../modules/config.md)
- [iteration_service](../modules/iteration_service.md)
- [iterations](../modules/iterations.md)
- [language_service](../modules/language_service.md)
- [query_limits](../modules/query_limits.md)
- [quota_planning](../modules/quota_planning.md)
- [schemas_team](../modules/schemas_team.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_iteration_model_target
    participant p1 as IterationModelTargetService.list
    participant p2 as IterationModelTargetService
    participant p3 as _target_not_found
    participant p4 as IterationModelTargetService._iteration
    participant p5 as IterationModelTargetService._listing
    participant p6 as IterationModelTargetService._plan
    participant p7 as require_project
    participant p8 as get_settings
    participant p9 as TeamService.get_by_iteration
    participant p10 as QuotaPlanner.plan
    participant p11 as requesting_dispatch_team
    participant p12 as resolve_runtime_ui_language
    participant p13 as resolve_quota_profiles
    participant p14 as read_access
    participant p15 as working_today
    participant p16 as TeamService._attach_assignee_profiles
    participant p17 as QuotaPlanner._open_work
    participant p18 as _hours
    participant p19 as QuotaPlanner._pace_hours
    participant p20 as QuotaPlanner._windows
    participant p21 as QuotaPlanner._issue
    participant p22 as QuotaPlanner._allocation_units
    participant p23 as QuotaPlanner._shared
    participant p24 as QuotaPlanner._drift
    participant p25 as IterationService.get_by_id
    participant p26 as IterationService
    participant p27 as internal_authority
    participant p28 as IterationModelTargetService._item
    participant p29 as HTTPException
    participant p30 as (…).all (backend/app/services/quot…delTargetService._listing)
    p0->>p1: IterationModelTargetService.list
    p0->>p2: IterationModelTargetService
    p0->>p3: _target_not_found
    p1->>p4: IterationModelTargetService._iteration
    p1->>p5: IterationModelTargetService._listing
    p5->>p6: IterationModelTargetService._plan
    p4->>p7: require_project
    p7->>p8: get_settings
    p6->>p9: TeamService.get_by_iteration
    p6->>p10: QuotaPlanner.plan
    p10->>p11: requesting_dispatch_team
    p10->>p12: resolve_runtime_ui_language
    p10->>p13: resolve_quota_profiles
    p10->>p14: read_access
    p10->>p15: working_today
    p9->>p16: TeamService._attach_assignee_profiles
    p10->>p17: QuotaPlanner._open_work
    p10->>p18: _hours
    p10->>p19: QuotaPlanner._pace_hours
    p10->>p20: QuotaPlanner._windows
    p10->>p21: QuotaPlanner._issue
    p10->>p22: QuotaPlanner._allocation_units
    p10->>p23: QuotaPlanner._shared
    p10->>p24: QuotaPlanner._drift
    p4->>p25: IterationService.get_by_id
    p4->>p26: IterationService
    p5->>p27: internal_authority
    p5->>p28: IterationModelTargetService._item
    p3-->>p29: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p5-->>p30: (…).all (backend/app/services/quot…delTargetService._listing)
```

> Call sequence diagram shows 30 of 359 interactions; 329 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 102 (101 omitted); unresolved 1 of 153 (152 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | external | 3 |
| `backend/app/services/quota_planning.py:IterationModelTargetService._iteration` | 3 | - | external | 1 |
| `backend/app/authority.py:require_project` | 15 | - | unresolved | 2 |
| `backend/app/config.py:get_settings` | 17 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 15 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/quota_planning.py:IterationModelTargetService._plan` | 23 | - | external | 1 |
| `backend/app/services/team_service.py:TeamService.get_by_iteration` | 25 | - | unresolved | 9 |
> Omission summary shows 8 of 77 groups; 69 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 105; effect analysis evaluated: 86, partial: 3, unavailable: 16. Counts include steps omitted from the displayed trace.

Collector observations for 89 source steps with known totals: observed: 441, emitted: 429, omitted: 12. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_iteration_model_target` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `IterationModelTargetService.list` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `IterationModelTargetService._iteration` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_iteration_model_target"]
    s2["2. IterationModelTargetService.list"]
    s3["3. IterationModelTargetService._iteration"]
    s4["4. IterationService.get_by_id"]
    s5["5. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s6["6. select(…).options(…).where(…).execution_options"]
    s7["7. select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)"]
    s8["8. select(…).options (backend/app/services/iter…terationService.get_by_id)"]
    s9["9. select (backend/app/services/iter…terationService.get_by_id)"]
    s10["10. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s11["11. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s12["12. result.scalar_one_or_none"]
    s1 -->|"IterationModelTargetService.list(iteration_id, catalog_key=catalog_key)"| s2
    s2 -->|"IterationModelTargetService._iteration(iteration_id, 'read')"| s3
    s3 -->|"IterationService.get_by_id(iteration_id, refresh=True)"| s4
    s4 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s5
    s4 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s6
    s4 -. "select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)(...)" .-> s7
    s4 -. "select(…).options (backend/app/services/iter…terationService.get_by_id)(selectinload(...), selectinload(...))" .-> s8
    s4 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s9
    s4 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.calendar)" .-> s10
    s4 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.project)" .-> s11
    s4 -. "result.scalar_one_or_none(data not statically known)" .-> s12
    click s1 "../modules/iterations.md"
    click s2 "../modules/quota_planning.md"
    click s3 "../modules/quota_planning.md"
    click s4 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_iteration_model_target` | `iteration_id: int`, `catalog_key: str`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `IterationModelTargetService.list` | `iteration_id: int`, `catalog_key: Optional[str]` | - | - | `...` |
| `IterationModelTargetService._iteration` | `iteration_id: int`, `action: str` | `self.db` | - | `iteration` |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_iteration_model_target | IterationModelTargetService.list | 270 | `IterationModelTargetService(db).list(iteration_id, catalog_key=catalog_key)` |
| IterationModelTargetService.list | IterationModelTargetService._iteration | 677 | `self._iteration(iteration_id, 'read')` |
| IterationModelTargetService._iteration | IterationService.get_by_id | 664 | `IterationService(self.db).get_by_id(iteration_id, refresh=True)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 353 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 354 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where (backend/app/services/iter…terationService.get_by_id) | 354 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options (backend/app/services/iter…terationService.get_by_id) | 354 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 354 | `select(Iteration)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 356 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 357 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 362 | `result.scalar_one_or_none(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 353 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 354 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 354 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 354 |
| external_call | `IterationService.get_by_id` | `select` | 354 |
| external_call | `IterationService.get_by_id` | `selectinload` | 356 |
| external_call | `IterationService.get_by_id` | `selectinload` | 357 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 362 |
| step_limit | `get_iteration_model_target` | `first 12 steps` | 0 |
| truncated_flow | `get_iteration_model_target` | `depth limit` | 0 |

## Behavior

This flow starts at `get_iteration_model_target` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
