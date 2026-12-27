# get_supplier_account

**Entry point:** `get_supplier_account` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_limit_service](../modules/supplier_limit_service.md), and 3 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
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
    participant p7 as SupplierLimitService.hold_ends
    participant p8 as SupplierQuotaService._state_view
    participant p9 as observe_window
    participant p10 as SupplierLimitService.view
    participant p11 as SupplierQuotaService.session_limit
    participant p12 as SupplierQuotaService._worker_view
    participant p13 as next_instance
    participant p14 as default_min_reservation
    participant p15 as SupplierLimitService._cost_view
    participant p16 as SupplierLimitService.active_holds
    participant p17 as month_bounds
    participant p18 as SupplierLimitService.position
    participant p19 as _allocation_view
    participant p20 as internal_authority
    participant p21 as SupplierQuotaService._account
    participant p22 as as_utc
    participant p23 as utc_now
    participant p24 as AuthorityError
    participant p25 as SupplierQuotaService._windows
    participant p26 as SupplierLimitService
    participant p27 as SupplierQuotaService._latest_state
    participant p28 as SupplierRunService.flag_counts
    participant p29 as isinstance
    participant p30 as exc.detail
    p0->>p1: SupplierQuotaService.get_account
    p0->>p2: _access
    p0->>p3: SupplierQuotaService
    p0->>p4: _refuse
    p2->>p5: read_access
    p1->>p6: SupplierQuotaService.account_view
    p6->>p7: SupplierLimitService.hold_ends
    p6->>p8: SupplierQuotaService._state_view
    p6->>p9: observe_window
    p6->>p10: SupplierLimitService.view
    p6->>p11: SupplierQuotaService.session_limit
    p6->>p12: SupplierQuotaService._worker_view
    p8->>p13: next_instance
    p9->>p14: default_min_reservation
    p10->>p15: SupplierLimitService._cost_view
    p10->>p16: SupplierLimitService.active_holds
    p13->>p17: month_bounds
    p15->>p18: SupplierLimitService.position
    p15->>p19: _allocation_view
    p1->>p20: internal_authority
    p1->>p21: SupplierQuotaService._account
    p6->>p22: as_utc
    p6->>p23: utc_now
    p5->>p24: AuthorityError
    p6->>p25: SupplierQuotaService._windows
    p6->>p26: SupplierLimitService
    p6->>p27: SupplierQuotaService._latest_state
    p6->>p28: SupplierRunService.flag_counts
    p4-->>p29: isinstance(exc, SupplierQuotaError)
    p4-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 218 interactions; 188 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 42 (41 omitted); unresolved 1 of 85 (84 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:internal_authority` | 3 | - | unresolved | 1 |
| `backend/app/utils/time.py:as_utc` | 6 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 9 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 11 | - | external | 2 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 11 | - | unresolved | 4 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService.hold_ends` | 18 | - | unresolved | 7 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService.hold_ends` | 18 | - | external | 2 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService.hold_ends` | 18 | [backend/app/utils/time.py](../modules/time.md) | internal | 1 |
> Omission summary shows 8 of 65 groups; 57 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 92; effect analysis evaluated: 87, partial: 1, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 88 source steps with known totals: observed: 440, emitted: 437, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_supplier_account` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `SupplierQuotaService.get_account` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService.account_view` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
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
    click s3 "../modules/app_authority.md"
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
| `SupplierQuotaService.account_view` | `account: SupplierAccount`, `access: str`, `now: Optional[datetime]`, `viewer: Optional[AgentActor]` | `WORKER`, `PERCENT`, `PERCENT` | - | `...` |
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
| get_supplier_account | SupplierQuotaService.get_account | 148 | `SupplierQuotaService(db).get_account(account_id, access=_access(...))` |
| SupplierQuotaService.get_account | internal_authority | 534 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 197 | `db.info.get('authority_internal', False)` |
| SupplierQuotaService.get_account | SupplierQuotaService.account_view | 535 | `self.account_view(..., access=access)` |
| SupplierQuotaService.account_view | as_utc | 449 | `as_utc(...)` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |
| SupplierQuotaService.account_view | utc_now | 449 | `utc_now(data not statically known)` |
| utc_now | datetime.now | 13 | `datetime.now(UTC)` |
| SupplierQuotaService.account_view | SupplierQuotaService._windows | 456 | `self._windows(account.id)` |
| SupplierQuotaService._windows | list (backend/app/services/supp…lierQuotaService._windows) | 350 | `list(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `windows.append` | `SupplierQuotaService.account_view` | 460 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 197 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| external_call | `utc_now` | `datetime.now` | 13 |
| step_limit | `get_supplier_account` | `first 12 steps` | 0 |
| truncated_flow | `get_supplier_account` | `depth limit` | 0 |

## Behavior

This flow starts at `get_supplier_account` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
