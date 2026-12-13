# repair_quota_coverage

**Entry point:** `repair_quota_coverage` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [quota_coverage](../modules/quota_coverage.md), [supplier_accounts](../modules/supplier_accounts.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as repair_quota_coverage
    participant p1 as QuotaCoverageService(…).repair
    participant p2 as QuotaCoverageService
    participant p3 as _refuse
    participant p4 as isinstance
    participant p5 as HTTPException
    participant p6 as exc.detail
    participant p7 as str
    p0-->>p1: QuotaCoverageService(…).repair(actor_id, data)
    p0->>p2: QuotaCoverageService
    p0->>p3: _refuse
    p3-->>p4: isinstance(exc, SupplierQuotaError)
    p3-->>p5: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p3-->>p6: exc.detail
    p3-->>p4: isinstance(exc, LookupError)
    p3-->>p5: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p3-->>p7: str(exc)
```

> Call sequence diagram shows 9 of 9 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 5 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 7, emitted: 7, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `repair_quota_coverage` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `QuotaCoverageService(…).repair` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `QuotaCoverageService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_refuse` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. repair_quota_coverage"]
    s2["2. QuotaCoverageService(…).repair"]
    s3["3. QuotaCoverageService"]
    s4["4. _refuse"]
    s5["5. isinstance"]
    s6["6. HTTPException"]
    s7["7. exc.detail"]
    s8["8. isinstance"]
    s9["9. HTTPException"]
    s10["10. str"]
    s1 -. "QuotaCoverageService(…).repair(actor_id, data)" .-> s2
    s1 -->|"QuotaCoverageService(db)"| s3
    s1 -->|"_refuse(exc)"| s4
    s4 -. "isinstance(exc, SupplierQuotaError)" .-> s5
    s4 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s6
    s4 -. "exc.detail(data not statically known)" .-> s7
    s4 -. "isinstance(exc, LookupError)" .-> s8
    s4 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s9
    s4 -. "str(exc)" .-> s10
    click s1 "../modules/supplier_accounts.md"
    click s3 "../modules/quota_coverage.md"
    click s4 "../modules/supplier_accounts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `repair_quota_coverage` | `actor_id: int`, `data: AgentQuotaRepair`, `db: Database` | - | - | `...` |
| `QuotaCoverageService(…).repair` | - | - | - | - |
| `QuotaCoverageService` | - | - | - | - |
| `_refuse` | `exc: Exception` | `SupplierQuotaError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| repair_quota_coverage | QuotaCoverageService(…).repair | 138 | `QuotaCoverageService(db).repair(actor_id, data)` |
| repair_quota_coverage | QuotaCoverageService | 138 | `QuotaCoverageService(db)` |
| repair_quota_coverage | _refuse | 140 | `_refuse(exc)` |
| _refuse | isinstance | 51 | `isinstance(exc, SupplierQuotaError)` |
| _refuse | HTTPException | 52 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _refuse | exc.detail | 52 | `exc.detail(data not statically known)` |
| _refuse | isinstance | 53 | `isinstance(exc, LookupError)` |
| _refuse | HTTPException | 54 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _refuse | str | 55 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `repair_quota_coverage` | `QuotaCoverageService(db).repair` | 138 |
| external_call | `_refuse` | `isinstance` | 51 |
| external_call | `_refuse` | `HTTPException` | 52 |
| unresolved_call | `_refuse` | `exc.detail` | 52 |
| external_call | `_refuse` | `isinstance` | 53 |
| external_call | `_refuse` | `HTTPException` | 54 |

## Behavior

This flow starts at `repair_quota_coverage` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
