# metric_matches

**Entry point:** `metric_matches` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), [query_limits](../modules/query_limits.md), and 6 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [query_limits](../modules/query_limits.md)
- [release_service](../modules/release_service.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_display_state](../modules/task_display_state.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as metric_matches
    participant p1 as ReleaseService.get_by_id
    participant p2 as require_project
    participant p3 as ReleaseService
    participant p4 as ReleaseService.metric_task_ids
    participant p5 as aggregate_metrics
    participant p6 as get_settings
    participant p7 as ReleaseService._attach_work_metrics
    participant p8 as scoped_metric_tasks
    participant p9 as _scope_conditions
    participant p10 as working_today
    participant p11 as state_clause
    participant p12 as acceptance_exists
    participant p13 as displayed_state_expression
    participant p14 as qualifying_acceptance
    participant p15 as AuthorityError
    participant p16 as ReleaseService._release_options
    participant p17 as Settings
    participant p18 as utc_now
    participant p19 as HierarchyScopeError
    participant p20 as validate_state_filter
    participant p21 as current_acceptance
    participant p22 as _pm_team_read_scope
    participant p23 as as_utc
    participant p24 as withdrawn_by_successor
    participant p25 as CollectionLimitExceededError
    participant p26 as _independent_verdict
    participant p27 as _accepted_episode
    participant p28 as HTTPException
    participant p29 as db.get
    participant p30 as sum (backend/app/routers/task_domain.py:metric_matches)
    p0->>p1: ReleaseService.get_by_id
    p0->>p2: require_project
    p0->>p3: ReleaseService
    p0->>p4: ReleaseService.metric_task_ids
    p0->>p5: aggregate_metrics
    p2->>p6: get_settings
    p1->>p7: ReleaseService._attach_work_metrics
    p4->>p8: scoped_metric_tasks
    p5->>p9: _scope_conditions
    p5->>p10: working_today
    p5->>p11: state_clause
    p5->>p12: acceptance_exists
    p5->>p13: displayed_state_expression
    p12->>p14: qualifying_acceptance
    p2->>p15: AuthorityError
    p1->>p16: ReleaseService._release_options
    p6->>p17: Settings
    p5->>p18: utc_now
    p5->>p19: HierarchyScopeError
    p11->>p20: validate_state_filter
    p12->>p21: current_acceptance
    p9->>p22: _pm_team_read_scope
    p10->>p23: as_utc
    p13->>p24: withdrawn_by_successor
    p8->>p25: CollectionLimitExceededError
    p14->>p26: _independent_verdict
    p14->>p27: _accepted_episode
    p0-->>p28: HTTPException(422, detail=[...])
    p0-->>p29: db.get(Project, project_id)
    p0-->>p30: sum (backend/app/routers/task_domain.py:metric_matches)(...)
```

> Call sequence diagram shows 30 of 390 interactions; 360 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 146 (144 omitted); unresolved 1 of 205 (204 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:metric_matches` | 1 | - | external | 3 |
| `backend/app/services/release_service.py:ReleaseService.get_by_id` | 6 | - | unresolved | 4 |
| `backend/app/services/release_service.py:ReleaseService.get_by_id` | 6 | - | external | 1 |
| `backend/app/services/release_service.py:ReleaseService._release_options` | 11 | - | external | 3 |
| `backend/app/services/release_service.py:ReleaseService._attach_work_metrics` | 16 | [backend/app/services/release_service.py](../modules/release_service.md) | internal | 1 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 18 | - | external | 3 |
| `backend/app/services/work_metrics.py:scoped_metric_tasks` | 18 | - | unresolved | 6 |
| `backend/app/services/release_service.py:ReleaseService._attach_work_metrics` | 16 | [backend/app/services/work_metrics.py](../modules/services_work_metrics.md) | internal | 1 |
> Omission summary shows 8 of 40 groups; 32 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 40; effect analysis evaluated: 32, partial: 3, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 35 source steps with known totals: observed: 216, emitted: 204, omitted: 12. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `metric_matches` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `sum (backend/app/routers/task_domain.py:metric_matches)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ReleaseService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `ReleaseService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/rele…:ReleaseService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `ReleaseService._release_options` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. metric_matches"]
    s2["2. HTTPException"]
    s3["3. sum (backend/app/routers/task_domain.py:metric_matches)"]
    s4["4. HTTPException"]
    s5["5. ReleaseService"]
    s6["6. ReleaseService.get_by_id"]
    s7["7. self.db.execute"]
    s8["8. select(…).options(…).where"]
    s9["9. select(…).options"]
    s10["10. select (backend/app/services/rele…:ReleaseService.get_by_id)"]
    s11["11. ReleaseService._release_options"]
    s12["12. selectinload"]
    s1 -. "HTTPException(422, detail=[...])" .-> s2
    s1 -. "sum (backend/app/routers/task_domain.py:metric_matches)(...)" .-> s3
    s1 -. "HTTPException(422, detail=[...])" .-> s4
    s1 -->|"ReleaseService(db)"| s5
    s1 -->|"ReleaseService.get_by_id(release_id)"| s6
    s6 -. "self.db.execute(...)" .-> s7
    s6 -. "select(…).options(…).where(...)" .-> s8
    s6 -. "select(…).options(...)" .-> s9
    s6 -. "select (backend/app/services/rele…:ReleaseService.get_by_id)(Release)" .-> s10
    s6 -->|"ReleaseService._release_options(data not statically known)"| s11
    s11 -. "selectinload(Release.tasks)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s5 "../modules/release_service.md"
    click s6 "../modules/release_service.md"
    click s11 "../modules/release_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `metric_matches` | `db: DB`, `metric: str`, `project_id: int \| None`, `iteration_id: int \| None`, `release_id: int \| None`, `limit: int`, `after_id: int \| None` | - | - | `...`, `...` |
| `HTTPException` | - | - | - | - |
| `sum (backend/app/routers/task_domain.py:metric_matches)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `ReleaseService` | `db: AsyncSession` | - | `self.db` | - |
| `ReleaseService.get_by_id` | `release_id: int` | `Release` | - | `...` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/rele…:ReleaseService.get_by_id)` | - | - | - | - |
| `ReleaseService._release_options` | - | `Release` | - | `(...)` |
| `selectinload` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| metric_matches | HTTPException | 146 | `HTTPException(422, detail=[...])` |
| metric_matches | sum (backend/app/routers/task_domain.py:metric_matches) | 147 | `sum(...)` |
| metric_matches | HTTPException | 148 | `HTTPException(422, detail=[...])` |
| metric_matches | ReleaseService | 152 | `ReleaseService(db)` |
| metric_matches | ReleaseService.get_by_id | 153 | `releases.get_by_id(release_id)` |
| ReleaseService.get_by_id | self.db.execute | 163 | `self.db.execute(...)` |
| ReleaseService.get_by_id | select(…).options(…).where | 164 | `select(Release).options(*self._release_options()).where(...)` |
| ReleaseService.get_by_id | select(…).options | 164 | `select(Release).options(...)` |
| ReleaseService.get_by_id | select (backend/app/services/rele…:ReleaseService.get_by_id) | 164 | `select(Release)` |
| ReleaseService.get_by_id | ReleaseService._release_options | 165 | `self._release_options(data not statically known)` |
| ReleaseService._release_options | selectinload | 76 | `selectinload(Release.tasks)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `metric_matches` | `HTTPException` | 146 |
| external_call | `metric_matches` | `sum` | 147 |
| external_call | `metric_matches` | `HTTPException` | 148 |
| unresolved_call | `ReleaseService.get_by_id` | `self.db.execute` | 163 |
| unresolved_call | `ReleaseService.get_by_id` | `select(Release).options(*self._release_options()).where` | 164 |
| unresolved_call | `ReleaseService.get_by_id` | `select(Release).options` | 164 |
| external_call | `ReleaseService.get_by_id` | `select` | 164 |
| external_call | `ReleaseService._release_options` | `selectinload` | 76 |
| step_limit | `metric_matches` | `first 12 steps` | 0 |
| truncated_flow | `metric_matches` | `depth limit` | 0 |

## Behavior

This flow starts at `metric_matches` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
