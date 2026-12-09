# list_supplier_ledger

**Entry point:** `list_supplier_ledger` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_supplier_ledger
    participant p1 as SupplierQuotaService.ledger
    participant p2 as _access
    participant p3 as SupplierQuotaService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as AuthorityError
    participant p7 as internal_authority
    participant p8 as SupplierQuotaService._account
    participant p9 as isinstance
    participant p10 as exc.detail
    participant p11 as getattr
    participant p12 as HTTPException
    participant p13 as select(…).outerjoin(…).outerjoin(…).where
    participant p14 as select(…).outerjoin(…).outerjoin
    participant p15 as select(…).outerjoin
    participant p16 as str
    participant p17 as select
    participant p18 as query.where
    participant p19 as (…).all
    participant p20 as self.db.execute
    participant p21 as query.order_by(…).limit
    participant p22 as query.order_by
    participant p23 as SupplierQuotaLedgerEntry.id.desc
    participant p24 as items.append
    participant p25 as len
    participant p26 as db.info.get
    participant p27 as self.db.get
    participant p28 as authority.scopes.intersection
    p0->>p1: SupplierQuotaService.ledger
    p0->>p2: _access
    p0->>p3: SupplierQuotaService
    p0->>p4: _refuse
    p2->>p5: read_access
    p1->>p6: AuthorityError
    p1->>p7: internal_authority
    p1->>p8: SupplierQuotaService._account
    p4-->>p9: isinstance(exc, SupplierQuotaError)
    p4-->>p10: exc.detail
    p2-->>p11: getattr(request.state, 'authority', None)
    p4-->>p12: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p1-->>p13: select(…).outerjoin(…).outerjoin(…).where(...)
    p4-->>p9: isinstance(exc, LookupError)
    p1-->>p14: select(…).outerjoin(…).outerjoin(SupplierQuotaWindow, ...)
    p4-->>p12: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p1-->>p15: select(…).outerjoin(SupplierQuotaWindowState, ...)
    p4-->>p16: str(exc)
    p1-->>p17: select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key)
    p1-->>p18: query.where(...)
    p1-->>p19: (…).all
    p1-->>p20: self.db.execute(...)
    p1-->>p21: query.order_by(…).limit(...)
    p1-->>p22: query.order_by(SupplierQuotaLedgerEntry.id.desc(...))
    p1-->>p23: SupplierQuotaLedgerEntry.id.desc
    p1-->>p24: items.append({...})
    p1-->>p25: len(rows)
    p7-->>p26: db.info.get('authority_internal', False)
    p8-->>p27: self.db.get(SupplierAccount, account_id)
    p5-->>p28: authority.scopes.intersection({...})
```

> Call sequence diagram shows 30 of 35 interactions; 5 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 8 of 10 (2 omitted); unresolved 14 of 15 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._account` | 6 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 23 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/supplier_quota_service.py:read_access` | 23 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 23 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 7, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 41, emitted: 41, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_supplier_ledger` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `SupplierQuotaService.ledger` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService._account` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `LookupError` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).outerjoin(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).outerjoin` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_supplier_ledger"]
    s2["2. SupplierQuotaService.ledger"]
    s3["3. AuthorityError"]
    s4["4. internal_authority"]
    s5["5. db.info.get"]
    s6["6. SupplierQuotaService._account"]
    s7["7. self.db.get"]
    s8["8. LookupError"]
    s9["9. select(…).outerjoin(…).outerjoin(…).where"]
    s10["10. select(…).outerjoin(…).outerjoin"]
    s11["11. select(…).outerjoin"]
    s12["12. select"]
    s1 -->|"SupplierQuotaService.ledger(account_id, access=_access(...), before_id=before_id, limit=limit)"| s2
    s2 -->|"AuthorityError('ledger_read_not_permitted', 'The quota ledger is visible to operators and PM agents.')"| s3
    s2 -->|"internal_authority(self.db)"| s4
    s4 -. "db.info.get('authority_internal', False)" .-> s5
    s2 -->|"SupplierQuotaService._account(account_id)"| s6
    s6 -. "self.db.get(SupplierAccount, account_id)" .-> s7
    s6 -. "LookupError('Supplier account not found')" .-> s8
    s2 -. "select(…).outerjoin(…).outerjoin(…).where(...)" .-> s9
    s2 -. "select(…).outerjoin(…).outerjoin(SupplierQuotaWindow, ...)" .-> s10
    s2 -. "select(…).outerjoin(SupplierQuotaWindowState, ...)" .-> s11
    s2 -. "select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key)" .-> s12
    b0["mutation items.append"]
    s2 -. "mutation items.append" .-> b0
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_quota_service.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/app_authority.md"
    click s6 "../modules/supplier_quota_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_supplier_ledger` | `account_id: int`, `request: Request`, `db: Database`, `before_id: Optional[int]`, `limit: int` | - | - | `...` |
| `SupplierQuotaService.ledger` | `account_id: int`, `access: str`, `before_id: Optional[int]`, `limit: int` | `PERCENT`, `self.db`, `SupplierQuotaLedgerEntry`, `SupplierQuotaLedgerEntry`, `FULL` | - | `{...}` |
| `AuthorityError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `SupplierQuotaService._account` | `account_id: int` | `SupplierAccount` | - | `account` |
| `self.db.get` | - | - | - | - |
| `LookupError` | - | - | - | - |
| `select(…).outerjoin(…).outerjoin(…).where` | - | - | - | - |
| `select(…).outerjoin(…).outerjoin` | - | - | - | - |
| `select(…).outerjoin` | - | - | - | - |
| `select` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_supplier_ledger | SupplierQuotaService.ledger | 249 | `SupplierQuotaService(db).ledger(account_id, access=_access(...), before_id=before_id, limit=limit)` |
| SupplierQuotaService.ledger | AuthorityError | 442 | `AuthorityError('ledger_read_not_permitted', 'The quota ledger is visible to operators and PM agents.')` |
| SupplierQuotaService.ledger | internal_authority | 443 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 160 | `db.info.get('authority_internal', False)` |
| SupplierQuotaService.ledger | SupplierQuotaService._account | 444 | `self._account(account_id)` |
| SupplierQuotaService._account | self.db.get | 251 | `self.db.get(SupplierAccount, account_id)` |
| SupplierQuotaService._account | LookupError | 253 | `LookupError('Supplier account not found')` |
| SupplierQuotaService.ledger | select(…).outerjoin(…).outerjoin(…).where | 445 | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id).outerjoin(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where(...)` |
| SupplierQuotaService.ledger | select(…).outerjoin(…).outerjoin | 445 | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id).outerjoin(SupplierQuotaWindow, ...)` |
| SupplierQuotaService.ledger | select(…).outerjoin | 445 | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(SupplierQuotaWindowState, ...)` |
| SupplierQuotaService.ledger | select | 445 | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `items.append` | `SupplierQuotaService.ledger` | 454 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| unresolved_call | `SupplierQuotaService._account` | `self.db.get` | 251 |
| external_call | `SupplierQuotaService._account` | `LookupError` | 253 |
| unresolved_call | `SupplierQuotaService.ledger` | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id).outerjoin(SupplierQuotaWindow, SupplierQuotaWindow.id == SupplierQuotaWindowState.window_id).where` | 445 |
| unresolved_call | `SupplierQuotaService.ledger` | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin(SupplierQuotaWindowState, SupplierQuotaWindowState.id == SupplierQuotaLedgerEntry.window_state_id).outerjoin` | 445 |
| unresolved_call | `SupplierQuotaService.ledger` | `select(SupplierQuotaLedgerEntry, SupplierQuotaWindow.key).outerjoin` | 445 |
| external_call | `SupplierQuotaService.ledger` | `select` | 445 |
| step_limit | `list_supplier_ledger` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_supplier_ledger` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
