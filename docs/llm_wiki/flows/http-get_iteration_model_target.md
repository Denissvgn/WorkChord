# get_iteration_model_target

**Entry point:** `get_iteration_model_target` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [agent_dispatchability](../modules/agent_dispatchability.md), [app_authority](../modules/app_authority.md), [capacity_adjustments](../modules/capacity_adjustments.md), and 18 more

**Complete modules touched:**

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [app_authority](../modules/app_authority.md)
- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [config](../modules/config.md)
- [iteration_service](../modules/iteration_service.md)
- [iterations](../modules/iterations.md)
- [language_service](../modules/language_service.md)
- [not_found](../modules/not_found.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [quota_planning](../modules/quota_planning.md)
- [retained_work](../modules/retained_work.md)
- [schemas_team](../modules/schemas_team.md)
- [services_operating_teams](../modules/services_operating_teams.md)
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
    participant p3 as is_plain_lookup_error
    participant p4 as _target_not_found
    participant p5 as IterationModelTargetService._iteration
    participant p6 as IterationModelTargetService._listing
    participant p7 as IterationModelTargetService._plan
    participant p8 as require_project
    participant p9 as get_settings
    participant p10 as TeamService.get_by_iteration
    participant p11 as QuotaPlanner.plan
    participant p12 as requesting_dispatch_team
    participant p13 as resolve_runtime_ui_language
    participant p14 as resolve_quota_profiles
    participant p15 as QuotaPlanner._open_work
    participant p16 as QuotaPlanner._work_bases
    participant p17 as TeamService._attach_assignee_profiles
    participant p18 as read_access
    participant p19 as working_today
    participant p20 as _hours
    participant p21 as QuotaPlanner._pace_hours
    participant p22 as QuotaPlanner._windows
    participant p23 as QuotaPlanner._issue
    participant p24 as QuotaPlanner._allocation_units
    participant p25 as QuotaPlanner._shared
    participant p26 as QuotaPlanner._drift
    participant p27 as IterationService.get_by_id
    participant p28 as IterationService
    participant p29 as isinstance
    participant p30 as (…).all (backend/app/services/quot…delTargetService._listing)
    p0->>p1: IterationModelTargetService.list
    p0->>p2: IterationModelTargetService
    p0->>p3: is_plain_lookup_error
    p0->>p4: _target_not_found
    p1->>p5: IterationModelTargetService._iteration
    p1->>p6: IterationModelTargetService._listing
    p6->>p7: IterationModelTargetService._plan
    p5->>p8: require_project
    p8->>p9: get_settings
    p7->>p10: TeamService.get_by_iteration
    p7->>p11: QuotaPlanner.plan
    p11->>p12: requesting_dispatch_team
    p11->>p13: resolve_runtime_ui_language
    p11->>p14: resolve_quota_profiles
    p11->>p15: QuotaPlanner._open_work
    p11->>p16: QuotaPlanner._work_bases
    p10->>p17: TeamService._attach_assignee_profiles
    p11->>p18: read_access
    p11->>p19: working_today
    p11->>p20: _hours
    p11->>p21: QuotaPlanner._pace_hours
    p11->>p22: QuotaPlanner._windows
    p11->>p23: QuotaPlanner._issue
    p11->>p24: QuotaPlanner._allocation_units
    p11->>p25: QuotaPlanner._shared
    p11->>p26: QuotaPlanner._drift
    p5->>p27: IterationService.get_by_id
    p5->>p28: IterationService
    p3-->>p29: isinstance(exc, LookupError)
    p6-->>p30: (…).all (backend/app/services/quot…delTargetService._listing)
```

> Call sequence diagram shows 30 of 381 interactions; 351 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 110 (109 omitted); unresolved 1 of 156 (155 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | external | 3 |
| `backend/app/services/quota_planning.py:IterationModelTargetService._iteration` | 3 | - | external | 1 |
| `backend/app/authority.py:require_project` | 15 | - | unresolved | 3 |
| `backend/app/config.py:get_settings` | 17 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 15 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/quota_planning.py:IterationModelTargetService._plan` | 24 | - | external | 1 |
| `backend/app/services/team_service.py:TeamService.get_by_iteration` | 26 | - | unresolved | 9 |
> Omission summary shows 8 of 88 groups; 80 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 116; effect analysis evaluated: 101, partial: 4, unavailable: 11. Counts include steps omitted from the displayed trace.

Collector observations for 105 source steps with known totals: observed: 537, emitted: 523, omitted: 14. Unavailable totals are excluded.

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
| get_iteration_model_target | IterationModelTargetService.list | 285 | `IterationModelTargetService(db).list(iteration_id, catalog_key=catalog_key)` |
| IterationModelTargetService.list | IterationModelTargetService._iteration | 755 | `self._iteration(iteration_id, 'read')` |
| IterationModelTargetService._iteration | IterationService.get_by_id | 742 | `IterationService(self.db).get_by_id(iteration_id, refresh=True)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 364 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 365 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 370 | `result.scalar_one_or_none(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 361 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 362 |
| external_call | `IterationService.get_by_id` | `select` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 364 |
| external_call | `IterationService.get_by_id` | `selectinload` | 365 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 370 |
| step_limit | `get_iteration_model_target` | `first 12 steps` | 0 |
| truncated_flow | `get_iteration_model_target` | `depth limit` | 0 |

## Behavior

This flow starts at `get_iteration_model_target` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
