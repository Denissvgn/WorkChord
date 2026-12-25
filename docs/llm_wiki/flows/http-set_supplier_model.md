# set_supplier_model

**Entry point:** `set_supplier_model` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [supplier_accounts](../modules/supplier_accounts.md), [supplier_capacity_service](../modules/supplier_capacity_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as set_supplier_model
    participant p1 as SupplierCapacityService(…).set_model
    participant p2 as SupplierCapacityService
    participant p3 as _refuse
    participant p4 as isinstance
    participant p5 as HTTPException
    participant p6 as exc.detail
    participant p7 as str
    p0-->>p1: SupplierCapacityService(…).set_model(account_id, catalog_key, data)
    p0->>p2: SupplierCapacityService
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

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 19, emitted: 18, omitted: 1. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `set_supplier_model` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `SupplierCapacityService(…).set_model` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierCapacityService` | `available` | `partial` | `available` | `11` | `10` | `1` |
| `_refuse` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. set_supplier_model"]
    s2["2. SupplierCapacityService(…).set_model"]
    s3["3. SupplierCapacityService"]
    s4["4. _refuse"]
    s5["5. isinstance"]
    s6["6. HTTPException"]
    s7["7. exc.detail"]
    s8["8. isinstance"]
    s9["9. HTTPException"]
    s10["10. str"]
    s1 -. "SupplierCapacityService(…).set_model(account_id, catalog_key, data)" .-> s2
    s1 -->|"SupplierCapacityService(db)"| s3
    s1 -->|"_refuse(exc)"| s4
    s4 -. "isinstance(exc, SupplierQuotaError)" .-> s5
    s4 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s6
    s4 -. "exc.detail(data not statically known)" .-> s7
    s4 -. "isinstance(exc, LookupError)" .-> s8
    s4 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s9
    s4 -. "str(exc)" .-> s10
    click s1 "../modules/supplier_accounts.md"
    click s3 "../modules/supplier_capacity_service.md"
    click s4 "../modules/supplier_accounts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `set_supplier_model` | `account_id: int`, `catalog_key: str`, `data: SupplierModelSettingUpdate`, `db: Database` | - | - | `...` |
| `SupplierCapacityService(…).set_model` | - | - | - | - |
| `SupplierCapacityService` | `db`, `quota: Optional[SupplierQuotaService]` | - | `self.db`, `self.quota`, `self._accounts`, `self._windows`, `self._states`, `self._hold_ends`, `self._settings`, `self._learning` | - |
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
| set_supplier_model | SupplierCapacityService(…).set_model | 314 | `SupplierCapacityService(db).set_model(account_id, catalog_key, data)` |
| set_supplier_model | SupplierCapacityService | 314 | `SupplierCapacityService(db)` |
| set_supplier_model | _refuse | 316 | `_refuse(exc)` |
| _refuse | isinstance | 53 | `isinstance(exc, SupplierQuotaError)` |
| _refuse | HTTPException | 54 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _refuse | exc.detail | 54 | `exc.detail(data not statically known)` |
| _refuse | isinstance | 55 | `isinstance(exc, LookupError)` |
| _refuse | HTTPException | 56 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _refuse | str | 57 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `set_supplier_model` | `SupplierCapacityService(db).set_model` | 314 |
| external_call | `_refuse` | `isinstance` | 53 |
| external_call | `_refuse` | `HTTPException` | 54 |
| unresolved_call | `_refuse` | `exc.detail` | 54 |
| external_call | `_refuse` | `isinstance` | 55 |
| external_call | `_refuse` | `HTTPException` | 56 |

## Behavior

This flow starts at `set_supplier_model` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
