# execution_usage_summary

**Entry point:** `execution_usage_summary` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [delivery_metrics](../modules/delivery_metrics.md), [delivery_metrics_service](../modules/delivery_metrics_service.md), and 5 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [delivery_metrics](../modules/delivery_metrics.md)
- [delivery_metrics_service](../modules/delivery_metrics_service.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [query_limits](../modules/query_limits.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_execution_usage](../modules/schemas_execution_usage.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as execution_usage_summary
    participant p1 as ExecutionUsageService.summary
    participant p2 as domain_result
    participant p3 as ExecutionUsageService
    participant p4 as require_project
    participant p5 as run_identity
    participant p6 as DeliveryMetricsService.report
    participant p7 as get_settings
    participant p8 as DeliveryMetricsService._window_observations
    participant p9 as summarize_observations
    participant p10 as _samples
    participant p11 as validate_report_scope
    participant p12 as utc_now
    participant p13 as CollectionLimitExceededError
    participant p14 as add_exact
    participant p15 as estimate_cost
    participant p16 as DeliveryMetricsService
    participant p17 as ExecutionUsageSummary
    participant p18 as AuthorityError
    participant p19 as as_utc
    participant p20 as internal_authority
    participant p21 as DeliveryQueueItem
    participant p22 as DeliveryMetricsResponse
    participant p23 as Settings
    participant p24 as DurationSamples
    participant p25 as HTTPException
    participant p26 as exc.detail
    participant p27 as ValueError (backend/app/services/exec…utionUsageService.summary)
    participant p28 as self.db.get (backend/app/services/exec…utionUsageService.summary)
    p0->>p1: ExecutionUsageService.summary
    p0->>p2: domain_result
    p0->>p3: ExecutionUsageService
    p1->>p4: require_project
    p1->>p5: run_identity
    p1->>p6: DeliveryMetricsService.report
    p4->>p7: get_settings
    p6->>p8: DeliveryMetricsService._window_observations
    p6->>p9: summarize_observations
    p9->>p10: _samples
    p1->>p11: validate_report_scope
    p1->>p12: utc_now
    p1->>p13: CollectionLimitExceededError
    p1->>p14: add_exact
    p1->>p15: estimate_cost
    p1->>p16: DeliveryMetricsService
    p1->>p17: ExecutionUsageSummary
    p4->>p18: AuthorityError
    p5->>p19: as_utc
    p6->>p20: internal_authority
    p6->>p21: DeliveryQueueItem
    p6->>p22: DeliveryMetricsResponse
    p7->>p23: Settings
    p10->>p24: DurationSamples
    p2-->>p25: HTTPException(409, detail=exc.detail(...))
    p2-->>p26: exc.detail
    p1-->>p27: ValueError (backend/app/services/exec…utionUsageService.summary)('Observation window must be between 1 and 366 elapsed days')
    p2-->>p25: HTTPException(409, detail=exc.detail(...))
    p2-->>p26: exc.detail
    p1-->>p28: self.db.get (backend/app/services/exec…utionUsageService.summary)(Project, project_id)
```

> Call sequence diagram shows 30 of 310 interactions; 280 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 3 of 119 (116 omitted); unresolved 3 of 139 (136 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 6 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 1 |
| `backend/app/services/delivery_metrics_service.py:validate_report_scope` | 16 | - | external | 4 |
| `backend/app/authority.py:require_project` | 21 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 21 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/execution_usage_service.py:ExecutionUsageService.summary` | 14 | - | external | 41 |
| `backend/app/services/execution_usage_service.py:ExecutionUsageService.summary` | 14 | - | unresolved | 45 |
| `backend/app/utils/time.py:utc_now` | 32 | - | external | 1 |
> Omission summary shows 8 of 31 groups; 23 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 53; effect analysis evaluated: 35, partial: 3, unavailable: 15. Counts include steps omitted from the displayed trace.

Collector observations for 38 source steps with known totals: observed: 228, emitted: 209, omitted: 19. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `execution_usage_summary` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `domain_result` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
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
    s1["1. execution_usage_summary"]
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
    s2 -. "HTTPException(404, detail=str(...))" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(422, detail=[...])" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `execution_usage_summary` | `db: DB`, `project_id: int \| None`, `iteration_id: int \| None`, `lookback_days: int`, `budget_amount: Decimal \| None`, `budget_currency: str \| None`, `backlog: bool`, `all_projects: bool` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused` | - | `result` |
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
| execution_usage_summary | domain_result | 100 | `domain_result(...)` |
| domain_result | HTTPException | 60 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 60 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 62 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 62 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 65 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 67 | `str(exc)` |
| domain_result | HTTPException | 69 | `HTTPException(422, detail=[...])` |
| domain_result | str | 69 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 60 |
| unresolved_call | `domain_result` | `exc.detail` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `domain_result` | `exc.detail` | 62 |
| external_call | `domain_result` | `HTTPException` | 65 |
| unresolved_call | `domain_result` | `exc.detail` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| external_call | `domain_result` | `HTTPException` | 69 |
| step_limit | `execution_usage_summary` | `first 12 steps` | 0 |

## Behavior

This flow starts at `execution_usage_summary` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
