# get_supplier_account

**Entry point:** `get_supplier_account` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [authority](../modules/authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_limit_service](../modules/supplier_limit_service.md), and 3 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [supplier_accounts](../modules/supplier_accounts.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_supplier_account
    participant p1 as SupplierQuotaService.get_account
    participant p2 as _access
    participant p3 as SupplierQuotaService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as SupplierQuotaService.account_view
    participant p7 as SupplierQuotaService._state_view
    participant p8 as SupplierLimitService.view
    participant p9 as SupplierQuotaService.session_limit
    participant p10 as next_instance
    participant p11 as SupplierLimitService._cost_view
    participant p12 as SupplierLimitService.active_holds
    participant p13 as month_bounds
    participant p14 as SupplierLimitService.position
    participant p15 as _allocation_view
    participant p16 as internal_authority
    participant p17 as SupplierQuotaService._account
    participant p18 as as_utc
    participant p19 as utc_now
    participant p20 as AuthorityError
    participant p21 as SupplierQuotaService._windows
    participant p22 as SupplierQuotaService._latest_state
    participant p23 as SupplierRunService.flag_counts
    participant p24 as SupplierRunService
    participant p25 as SupplierLimitService
    participant p26 as _amount
    participant p27 as _public_notice
    participant p28 as _allocation_view.<locals>.share
    participant p29 as isinstance
    participant p30 as exc.detail
    p0->>p1: SupplierQuotaService.get_account
    p0->>p2: _access
    p0->>p3: SupplierQuotaService
    p0->>p4: _refuse
    p2->>p5: read_access
    p1->>p6: SupplierQuotaService.account_view
    p6->>p7: SupplierQuotaService._state_view
    p6->>p8: SupplierLimitService.view
    p6->>p9: SupplierQuotaService.session_limit
    p7->>p10: next_instance
    p8->>p11: SupplierLimitService._cost_view
    p8->>p12: SupplierLimitService.active_holds
    p10->>p13: month_bounds
    p11->>p14: SupplierLimitService.position
    p11->>p15: _allocation_view
    p1->>p16: internal_authority
    p1->>p17: SupplierQuotaService._account
    p6->>p18: as_utc
    p6->>p19: utc_now
    p5->>p20: AuthorityError
    p6->>p21: SupplierQuotaService._windows
    p6->>p22: SupplierQuotaService._latest_state
    p6->>p23: SupplierRunService.flag_counts
    p6->>p24: SupplierRunService
    p6->>p25: SupplierLimitService
    p7->>p26: _amount
    p8->>p27: _public_notice
    p15->>p28: _allocation_view.<locals>.share
    p4-->>p29: isinstance(exc, SupplierQuotaError)
    p4-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 171 interactions; 141 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 37 (36 omitted); unresolved 1 of 67 (66 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:internal_authority` | 3 | - | unresolved | 1 |
| `backend/app/utils/time.py:as_utc` | 6 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 9 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 11 | - | external | 2 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 11 | - | unresolved | 4 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._latest_state` | 18 | - | unresolved | 6 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._latest_state` | 18 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService.account_view` | 5 | - | unresolved | 5 |
> Omission summary shows 8 of 50 groups; 42 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 68; effect analysis evaluated: 62, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 62 source steps with known totals: observed: 285, emitted: 285, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_supplier_account` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `SupplierQuotaService.get_account` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService.account_view` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `as_utc` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `value.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.astimezone` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `utc_now` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `datetime.now` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService._windows` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `list (backend/app/services/supp…lierQuotaService._windows)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_supplier_account"]
    s2["2. SupplierQuotaService.get_account"]
    s3["3. internal_authority"]
    s4["4. db.info.get"]
    s5["5. SupplierQuotaService.account_view"]
    s6["6. as_utc"]
    s7["7. value.replace"]
    s8["8. value.astimezone"]
    s9["9. utc_now"]
    s10["10. datetime.now"]
    s11["11. SupplierQuotaService._windows"]
    s12["12. list (backend/app/services/supp…lierQuotaService._windows)"]
    s1 -->|"SupplierQuotaService.get_account(account_id, access=_access(...))"| s2
    s2 -->|"internal_authority(self.db)"| s3
    s3 -. "db.info.get('authority_internal', False)" .-> s4
    s2 -->|"SupplierQuotaService.account_view(..., access=access)"| s5
    s5 -->|"as_utc(...)"| s6
    s6 -. "value.replace(tzinfo=UTC)" .-> s7
    s6 -. "value.astimezone(UTC)" .-> s8
    s5 -->|"utc_now(data not statically known)"| s9
    s9 -. "datetime.now(UTC)" .-> s10
    s5 -->|"SupplierQuotaService._windows(account.id)"| s11
    s11 -. "list (backend/app/services/supp…lierQuotaService._windows)(...)" .-> s12
    b0["mutation windows.append"]
    s5 -. "mutation windows.append" .-> b0
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_quota_service.md"
    click s3 "../modules/authority.md"
    click s5 "../modules/supplier_quota_service.md"
    click s6 "../modules/time.md"
    click s9 "../modules/time.md"
    click s11 "../modules/supplier_quota_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_supplier_account` | `account_id: int`, `request: Request`, `db: Database` | - | - | `...` |
| `SupplierQuotaService.get_account` | `account_id: int`, `access: str` | `self.db` | - | `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `SupplierQuotaService.account_view` | `account: SupplierAccount`, `access: str`, `now: Optional[datetime]` | `PERCENT` | - | `{...}` |
| `as_utc` | `value: datetime` | `UTC`, `UTC` | - | `value.replace(...)`, `value.astimezone(...)` |
| `value.replace` | - | - | - | - |
| `value.astimezone` | - | - | - | - |
| `utc_now` | - | `UTC` | - | `datetime.now(...)` |
| `datetime.now` | - | - | - | - |
| `SupplierQuotaService._windows` | `account_id: int` | - | - | `list(...)` |
| `list (backend/app/services/supp…lierQuotaService._windows)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_supplier_account | SupplierQuotaService.get_account | 113 | `SupplierQuotaService(db).get_account(account_id, access=_access(...))` |
| SupplierQuotaService.get_account | internal_authority | 375 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 134 | `db.info.get('authority_internal', False)` |
| SupplierQuotaService.get_account | SupplierQuotaService.account_view | 376 | `self.account_view(..., access=access)` |
| SupplierQuotaService.account_view | as_utc | 326 | `as_utc(...)` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |
| SupplierQuotaService.account_view | utc_now | 326 | `utc_now(data not statically known)` |
| utc_now | datetime.now | 13 | `datetime.now(UTC)` |
| SupplierQuotaService.account_view | SupplierQuotaService._windows | 329 | `self._windows(account.id)` |
| SupplierQuotaService._windows | list (backend/app/services/supp…lierQuotaService._windows) | 227 | `list(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `windows.append` | `SupplierQuotaService.account_view` | 331 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 134 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| external_call | `utc_now` | `datetime.now` | 13 |
| step_limit | `get_supplier_account` | `first 12 steps` | 0 |
| truncated_flow | `get_supplier_account` | `depth limit` | 0 |

## Behavior

This flow starts at `get_supplier_account` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
