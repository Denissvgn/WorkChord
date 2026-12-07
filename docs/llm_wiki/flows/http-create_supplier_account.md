# create_supplier_account

**Entry point:** `create_supplier_account` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [supplier_accounts](../modules/supplier_accounts.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_supplier_account
    participant p1 as SupplierQuotaService(…).create_account
    participant p2 as SupplierQuotaService
    participant p3 as _refuse
    participant p4 as isinstance
    participant p5 as HTTPException
    participant p6 as exc.detail
    participant p7 as str
    p0-->>p1: SupplierQuotaService(…).create_account(data)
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

Collector observations for 2 source steps with known totals: observed: 6, emitted: 6, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_supplier_account` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `SupplierQuotaService(…).create_account` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. create_supplier_account"]
    s2["2. SupplierQuotaService(…).create_account"]
    s3["3. SupplierQuotaService"]
    s4["4. _refuse"]
    s5["5. isinstance"]
    s6["6. HTTPException"]
    s7["7. exc.detail"]
    s8["8. isinstance"]
    s9["9. HTTPException"]
    s10["10. str"]
    s1 -. "SupplierQuotaService(…).create_account(data)" .-> s2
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
| `create_supplier_account` | `data: SupplierAccountCreate`, `db: Database` | - | - | `...` |
| `SupplierQuotaService(…).create_account` | - | - | - | - |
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
| create_supplier_account | SupplierQuotaService(…).create_account | 105 | `SupplierQuotaService(db).create_account(data)` |
| create_supplier_account | SupplierQuotaService | 105 | `SupplierQuotaService(db)` |
| create_supplier_account | _refuse | 107 | `_refuse(exc)` |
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
| unresolved_call | `create_supplier_account` | `SupplierQuotaService(db).create_account` | 105 |
| external_call | `_refuse` | `isinstance` | 41 |
| external_call | `_refuse` | `HTTPException` | 42 |
| unresolved_call | `_refuse` | `exc.detail` | 42 |
| external_call | `_refuse` | `isinstance` | 43 |
| external_call | `_refuse` | `HTTPException` | 44 |

## Behavior

Creates a supplier account; workspace admin authority is required, and an API account (whose month limit is a cost total) can only be created by a person, never an agent key. The key defaults to `<provider>-<harness>-subscription` or `<provider>-api` and must be unused (`supplier_account_key_taken`). A subscription account gets a `weekly` window with a 100% limit and a default run estimate of 2%; an API account gets a `month` window with the given limit, starting its first instance at the billing-cycle day. Target utilization defaults to 80%. Each step adds a configuration entry to the append-only quota ledger with the principal and reason, and the response is the account at full visibility.
