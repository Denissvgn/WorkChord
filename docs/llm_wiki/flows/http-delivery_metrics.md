# delivery_metrics

**Entry point:** `delivery_metrics` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [delivery_metrics](../modules/delivery_metrics.md), [delivery_metrics_service](../modules/delivery_metrics_service.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [delivery_metrics](../modules/delivery_metrics.md)
- [delivery_metrics_service](../modules/delivery_metrics_service.md)
- [not_found](../modules/not_found.md)
- [query_limits](../modules/query_limits.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as delivery_metrics
    participant p1 as DeliveryMetricsService.report
    participant p2 as domain_result
    participant p3 as DeliveryMetricsService
    participant p4 as require_project
    participant p5 as DeliveryMetricsService._window_observations
    participant p6 as summarize_observations
    participant p7 as get_settings
    participant p8 as _samples
    participant p9 as validate_report_scope
    participant p10 as NotFoundError
    participant p11 as as_utc
    participant p12 as utc_now
    participant p13 as CollectionLimitExceededError
    participant p14 as internal_authority
    participant p15 as DeliveryQueueItem
    participant p16 as DeliveryMetricsResponse
    participant p17 as AuthorityError
    participant p18 as Settings
    participant p19 as DurationSamples
    participant p20 as HTTPException
    participant p21 as exc.detail
    participant p22 as ValueError (backend/app/services/deli…veryMetricsService.report)
    participant p23 as self.db.get
    participant p24 as str
    p0->>p1: DeliveryMetricsService.report
    p0->>p2: domain_result
    p0->>p3: DeliveryMetricsService
    p1->>p4: require_project
    p1->>p5: DeliveryMetricsService._window_observations
    p1->>p6: summarize_observations
    p4->>p7: get_settings
    p6->>p8: _samples
    p1->>p9: validate_report_scope
    p1->>p10: NotFoundError
    p1->>p11: as_utc
    p1->>p12: utc_now
    p1->>p13: CollectionLimitExceededError
    p1->>p14: internal_authority
    p1->>p15: DeliveryQueueItem
    p1->>p16: DeliveryMetricsResponse
    p4->>p17: AuthorityError
    p7->>p18: Settings
    p8->>p19: DurationSamples
    p2-->>p20: HTTPException(409, detail=exc.detail(...))
    p2-->>p21: exc.detail
    p1-->>p22: ValueError (backend/app/services/deli…veryMetricsService.report)('Observation window must be between 1 and 366 elapsed days')
    p2-->>p20: HTTPException(409, detail=exc.detail(...))
    p2-->>p21: exc.detail
    p1-->>p23: self.db.get(Project, project_id)
    p2-->>p20: HTTPException(422, detail=exc.detail(...))
    p2-->>p21: exc.detail
    p1-->>p23: self.db.get(Iteration, iteration_id)
    p2-->>p20: HTTPException(422, detail=[...])
    p2-->>p24: str(exc)
```

> Call sequence diagram shows 30 of 198 interactions; 168 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 72 (66 omitted); unresolved 5 of 89 (84 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 5 |
| `backend/app/services/delivery_metrics_service.py:validate_report_scope` | 17 | - | external | 4 |
| `backend/app/authority.py:require_project` | 23 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 23 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/delivery_metrics_service.py:DeliveryMetricsService.report` | 16 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/utils/time.py:as_utc` | 35 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 38 | - | external | 1 |
| `backend/app/services/delivery_metrics_service.py:DeliveryMetricsService.report` | 16 | - | external | 22 |
> Omission summary shows 8 of 21 groups; 13 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 38; effect analysis evaluated: 23, partial: 1, unavailable: 14. Counts include steps omitted from the displayed trace.

Collector observations for 24 source steps with known totals: observed: 140, emitted: 130, omitted: 10. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `delivery_metrics` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. delivery_metrics"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. str"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `delivery_metrics` | `db: DB`, `project_id: int \| None`, `iteration_id: int \| None`, `lookback_days: int`, `backlog: bool`, `all_projects: bool`, `all_projects_backlog: bool` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| delivery_metrics | domain_result | 102 | `domain_result(...)` |
| domain_result | HTTPException | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str | 79 | `str(exc)` |
| domain_result | HTTPException | 81 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 81 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `delivery_metrics` | `first 12 steps` | 0 |

## Behavior

This flow starts at `delivery_metrics` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
