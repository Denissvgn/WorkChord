# remove_supplier_allocation

**Entry point:** `remove_supplier_allocation` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_limit_service](../modules/supplier_limit_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as remove_supplier_allocation
    participant p1 as SupplierLimitService(…).remove_allocation
    participant p2 as SupplierLimitService
    participant p3 as SupplierAllocationSet
    participant p4 as _refuse
    participant p5 as isinstance
    participant p6 as HTTPException
    participant p7 as exc.detail
    participant p8 as str
    p0-->>p1: SupplierLimitService(…).remove_allocation(account_id, actor_id, SupplierAllocationSet(...))
    p0->>p2: SupplierLimitService
    p0->>p3: SupplierAllocationSet
    p0->>p4: _refuse
    p4-->>p5: isinstance(exc, SupplierQuotaError)
    p4-->>p6: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p4-->>p7: exc.detail
    p4-->>p5: isinstance(exc, LookupError)
    p4-->>p6: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p4-->>p8: str(exc)
```

> Call sequence diagram shows 10 of 10 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 5 of 5 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 2, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 9, emitted: 9, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `remove_supplier_allocation` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `SupplierLimitService(…).remove_allocation` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierLimitService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `SupplierAllocationSet` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_refuse` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. remove_supplier_allocation"]
    s2["2. SupplierLimitService(…).remove_allocation"]
    s3["3. SupplierLimitService"]
    s4["4. SupplierAllocationSet"]
    s5["5. _refuse"]
    s6["6. isinstance"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. isinstance"]
    s10["10. HTTPException"]
    s11["11. str"]
    s1 -. "SupplierLimitService(…).remove_allocation(account_id, actor_id, SupplierAllocationSet(...))" .-> s2
    s1 -->|"SupplierLimitService(db)"| s3
    s1 -->|"SupplierAllocationSet(amount=0, reason=reason, expected_revision=expected_revision)"| s4
    s1 -->|"_refuse(exc)"| s5
    s5 -. "isinstance(exc, SupplierQuotaError)" .-> s6
    s5 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s7
    s5 -. "exc.detail(data not statically known)" .-> s8
    s5 -. "isinstance(exc, LookupError)" .-> s9
    s5 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s10
    s5 -. "str(exc)" .-> s11
    click s1 "../modules/supplier_accounts.md"
    click s3 "../modules/supplier_limit_service.md"
    click s4 "../modules/schemas_supplier_quota.md"
    click s5 "../modules/supplier_accounts.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `remove_supplier_allocation` | `account_id: int`, `actor_id: int`, `db: Database`, `expected_revision: Optional[int]`, `reason: Optional[str]` | - | - | `...` |
| `SupplierLimitService(…).remove_allocation` | - | - | - | - |
| `SupplierLimitService` | - | - | - | - |
| `SupplierAllocationSet` | - | - | - | - |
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
| remove_supplier_allocation | SupplierLimitService(…).remove_allocation | 208 | `SupplierLimitService(db).remove_allocation(account_id, actor_id, SupplierAllocationSet(...))` |
| remove_supplier_allocation | SupplierLimitService | 208 | `SupplierLimitService(db)` |
| remove_supplier_allocation | SupplierAllocationSet | 209 | `SupplierAllocationSet(amount=0, reason=reason, expected_revision=expected_revision)` |
| remove_supplier_allocation | _refuse | 211 | `_refuse(exc)` |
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
| unresolved_call | `remove_supplier_allocation` | `SupplierLimitService(db).remove_allocation` | 208 |
| external_call | `_refuse` | `isinstance` | 41 |
| external_call | `_refuse` | `HTTPException` | 42 |
| unresolved_call | `_refuse` | `exc.detail` | 42 |
| external_call | `_refuse` | `isinstance` | 43 |
| external_call | `_refuse` | `HTTPException` | 44 |

## Behavior

This flow starts at `remove_supplier_allocation` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
