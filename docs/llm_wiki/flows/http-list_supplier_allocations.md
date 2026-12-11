# list_supplier_allocations

**Entry point:** `list_supplier_allocations` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_limit_service](../modules/supplier_limit_service.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [supplier_accounts](../modules/supplier_accounts.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_supplier_allocations
    participant p1 as SupplierLimitService.list_allocations
    participant p2 as _access
    participant p3 as SupplierLimitService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as SupplierLimitService._cost_view
    participant p7 as SupplierLimitService.position
    participant p8 as _allocation_view
    participant p9 as _allocation_view.<locals>.share
    participant p10 as SupplierLimitService._month_window
    participant p11 as month_bounds
    participant p12 as default_min_reservation
    participant p13 as internal_authority
    participant p14 as SupplierQuotaError
    participant p15 as as_utc
    participant p16 as utc_now
    participant p17 as AuthorityError
    participant p18 as _amount
    participant p19 as CostPosition
    participant p20 as _add_months
    participant p21 as isinstance
    participant p22 as self.quota._account
    participant p23 as getattr
    participant p24 as HTTPException
    participant p25 as exc.detail
    participant p26 as str (backend/app/routers/supplier_accounts.py:_refuse)
    participant p27 as db.info.get
    participant p28 as authority.scopes.intersection
    p0->>p1: SupplierLimitService.list_allocations
    p0->>p2: _access
    p0->>p3: SupplierLimitService
    p0->>p4: _refuse
    p2->>p5: read_access
    p1->>p6: SupplierLimitService._cost_view
    p6->>p7: SupplierLimitService.position
    p6->>p8: _allocation_view
    p8->>p9: _allocation_view.<locals>.share
    p7->>p10: SupplierLimitService._month_window
    p7->>p11: month_bounds
    p7->>p12: default_min_reservation
    p1->>p13: internal_authority
    p1->>p14: SupplierQuotaError
    p1->>p15: as_utc
    p1->>p16: utc_now
    p5->>p17: AuthorityError
    p6->>p18: _amount
    p7->>p19: CostPosition
    p11->>p20: _add_months
    p4-->>p21: isinstance(exc, SupplierQuotaError)
    p1-->>p22: self.quota._account(account_id)
    p2-->>p23: getattr(request.state, 'authority', None)
    p4-->>p24: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p4-->>p25: exc.detail
    p4-->>p21: isinstance(exc, LookupError)
    p4-->>p24: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p4-->>p26: str (backend/app/routers/supplier_accounts.py:_refuse)(exc)
    p13-->>p27: db.info.get('authority_internal', False)
    p5-->>p28: authority.scopes.intersection({...})
```

> Call sequence diagram shows 30 of 99 interactions; 69 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 26 (20 omitted); unresolved 4 of 35 (31 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService.position` | 8 | [backend/app/utils/time.py](../modules/time.md) | internal | 4 |
| `backend/app/utils/time.py:as_utc` | 9 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 12 | - | external | 1 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService._month_window` | 14 | - | unresolved | 3 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService._month_window` | 14 | - | external | 3 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService._month_window` | 14 | [backend/app/services/supplier_quota_service.py](../modules/supplier_quota_service.md) | internal | 1 |
| `backend/app/services/supplier_quota_service.py:_amount` | 19 | - | unresolved | 1 |
| `backend/app/services/supplier_quota_service.py:_amount` | 19 | - | external | 1 |
> Omission summary shows 8 of 27 groups; 19 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 39; effect analysis evaluated: 34, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 34 source steps with known totals: observed: 158, emitted: 158, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_supplier_allocations` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `SupplierLimitService.list_allocations` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.quota._account` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `SupplierLimitService._cost_view` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `SupplierLimitService.position` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `as_utc` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `value.replace (backend/app/utils/time.py:as_utc)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.astimezone` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `utc_now` | `available` | `evaluated` | `available` | `2` | `2` | `0` |

```mermaid
flowchart LR
    s1["1. list_supplier_allocations"]
    s2["2. SupplierLimitService.list_allocations"]
    s3["3. internal_authority"]
    s4["4. db.info.get"]
    s5["5. self.quota._account"]
    s6["6. SupplierQuotaError"]
    s7["7. SupplierLimitService._cost_view"]
    s8["8. SupplierLimitService.position"]
    s9["9. as_utc"]
    s10["10. value.replace (backend/app/utils/time.py:as_utc)"]
    s11["11. value.astimezone"]
    s12["12. utc_now"]
    s1 -->|"SupplierLimitService.list_allocations(account_id, access=_access(...))"| s2
    s2 -->|"internal_authority(self.db)"| s3
    s3 -. "db.info.get('authority_internal', False)" .-> s4
    s2 -. "self.quota._account(account_id)" .-> s5
    s2 -->|"SupplierQuotaError('supplier_account_not_api', 'Only API accounts have cost allocations.', 422)"| s6
    s2 -->|"SupplierLimitService._cost_view(account, ..., as_utc(...))"| s7
    s7 -->|"SupplierLimitService.position(account, now=now)"| s8
    s8 -->|"as_utc(...)"| s9
    s9 -. "value.replace (backend/app/utils/time.py:as_utc)(tzinfo=UTC)" .-> s10
    s9 -. "value.astimezone(UTC)" .-> s11
    s8 -->|"utc_now(data not statically known)"| s12
    b0["mutation allocations.append"]
    s7 -. "mutation allocations.append" .-> b0
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_limit_service.md"
    click s3 "../modules/app_authority.md"
    click s6 "../modules/supplier_quota_service.md"
    click s7 "../modules/supplier_limit_service.md"
    click s8 "../modules/supplier_limit_service.md"
    click s9 "../modules/time.md"
    click s12 "../modules/time.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_supplier_allocations` | `account_id: int`, `request: Request`, `db: Database` | - | - | `...` |
| `SupplierLimitService.list_allocations` | `account_id: int`, `access: str` | `self.db`, `PERCENT` | - | `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `self.quota._account` | - | - | - | - |
| `SupplierQuotaError` | - | - | - | - |
| `SupplierLimitService._cost_view` | `account: SupplierAccount`, `amounts: bool`, `now: datetime` | `ZERO` | - | `None`, `view` |
| `SupplierLimitService.position` | `account: SupplierAccount`, `actor_id: Optional[int]`, `now: Optional[datetime]` | `ZERO`, `SupplierCostAllocation`, `SupplierRunCharge`, `SupplierRunCharge`, `SupplierRunCharge` | `position.allocation`, `position.agent_reserved`, `position.agent_spent` | `None`, `position` |
| `as_utc` | `value: datetime` | `UTC`, `UTC` | - | `value.replace(...)`, `value.astimezone(...)` |
| `value.replace (backend/app/utils/time.py:as_utc)` | - | - | - | - |
| `value.astimezone` | - | - | - | - |
| `utc_now` | - | `UTC` | - | `datetime.now(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_supplier_allocations | SupplierLimitService.list_allocations | 198 | `SupplierLimitService(db).list_allocations(account_id, access=_access(...))` |
| SupplierLimitService.list_allocations | internal_authority | 606 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 172 | `db.info.get('authority_internal', False)` |
| SupplierLimitService.list_allocations | self.quota._account | 607 | `self.quota._account(account_id)` |
| SupplierLimitService.list_allocations | SupplierQuotaError | 609 | `SupplierQuotaError('supplier_account_not_api', 'Only API accounts have cost allocations.', 422)` |
| SupplierLimitService.list_allocations | SupplierLimitService._cost_view | 610 | `self._cost_view(account, ..., as_utc(...))` |
| SupplierLimitService._cost_view | SupplierLimitService.position | 573 | `self.position(account, now=now)` |
| SupplierLimitService.position | as_utc | 170 | `as_utc(...)` |
| as_utc | value.replace (backend/app/utils/time.py:as_utc) | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |
| SupplierLimitService.position | utc_now | 170 | `utc_now(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `allocations.append` | `SupplierLimitService._cost_view` | 584 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 172 |
| unresolved_call | `SupplierLimitService.list_allocations` | `self.quota._account` | 607 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| step_limit | `list_supplier_allocations` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_supplier_allocations` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
