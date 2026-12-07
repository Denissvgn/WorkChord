# record_supplier_quota_measurement

**Entry point:** `record_supplier_quota_measurement` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [supplier_accounts](../modules/supplier_accounts.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as record_supplier_quota_measurement
    participant p1 as SupplierQuotaService(…).record_measurement
    participant p2 as SupplierQuotaService
    participant p3 as _refuse
    participant p4 as isinstance
    participant p5 as HTTPException
    participant p6 as exc.detail
    participant p7 as str
    p0-->>p1: SupplierQuotaService(…).record_measurement(actor, data)
    p0->>p2: SupplierQuotaService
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
| `record_supplier_quota_measurement` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `SupplierQuotaService(…).record_measurement` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_refuse` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. record_supplier_quota_measurement"]
    s2["2. SupplierQuotaService(…).record_measurement"]
    s3["3. SupplierQuotaService"]
    s4["4. _refuse"]
    s5["5. isinstance"]
    s6["6. HTTPException"]
    s7["7. exc.detail"]
    s8["8. isinstance"]
    s9["9. HTTPException"]
    s10["10. str"]
    s1 -. "SupplierQuotaService(…).record_measurement(actor, data)" .-> s2
    s1 -->|"SupplierQuotaService(db)"| s3
    s1 -->|"_refuse(exc)"| s4
    s4 -. "isinstance(exc, SupplierQuotaError)" .-> s5
    s4 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s6
    s4 -. "exc.detail(data not statically known)" .-> s7
    s4 -. "isinstance(exc, LookupError)" .-> s8
    s4 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s9
    s4 -. "str(exc)" .-> s10
    click s1 "../modules/supplier_accounts.md"
    click s3 "../modules/supplier_quota_service.md"
    click s4 "../modules/supplier_accounts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `record_supplier_quota_measurement` | `data: SupplierQuotaMeasurement`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: Database` | - | - | `...` |
| `SupplierQuotaService(…).record_measurement` | - | - | - | - |
| `SupplierQuotaService` | - | - | - | - |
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
| record_supplier_quota_measurement | SupplierQuotaService(…).record_measurement | 74 | `SupplierQuotaService(db).record_measurement(actor, data)` |
| record_supplier_quota_measurement | SupplierQuotaService | 74 | `SupplierQuotaService(db)` |
| record_supplier_quota_measurement | _refuse | 76 | `_refuse(exc)` |
| _refuse | isinstance | 41 | `isinstance(exc, SupplierQuotaError)` |
| _refuse | HTTPException | 42 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _refuse | exc.detail | 42 | `exc.detail(data not statically known)` |
| _refuse | isinstance | 43 | `isinstance(exc, LookupError)` |
| _refuse | HTTPException | 44 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _refuse | str | 45 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `record_supplier_quota_measurement` | `SupplierQuotaService(db).record_measurement` | 74 |
| external_call | `_refuse` | `isinstance` | 41 |
| external_call | `_refuse` | `HTTPException` | 42 |
| unresolved_call | `_refuse` | `exc.detail` | 42 |
| external_call | `_refuse` | `isinstance` | 43 |
| external_call | `_refuse` | `HTTPException` | 44 |

## Behavior

`POST /api/agent/supplier-quota/measurements` records what the agent's harness usage display shows: weekly windows (key, used percent, reset time), `observed_at`, an optional harness and an optional `session_limited_until`. It refuses an observation more than five minutes in the future, a reset not after `observed_at` or more than 31 days ahead, and a session limit more than seven days ahead.

Locks are taken actor first, then account. The first measurement of an agent without an account creates and links its subscription account (`<provider>-<harness>-subscription`), which needs a bound catalog model and a known harness. Under the account lock it records nothing when the actor opted out, was relinked, or the account is disabled or not a subscription, and reports the reason. Each window is set from the measurement: the newest observation wins, an older one is recorded as superseded, a measured reset closes the old window instance, and a repeated measurement with different values is a conflict. Run estimates are then replaced by measured usage. A session limit is informational and cleared by the next measurement without one. The response shows the account at the caller's visibility (amounts for PM readers, the worker's own view otherwise).
