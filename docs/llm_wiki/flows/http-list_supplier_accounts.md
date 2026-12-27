# list_supplier_accounts

**Entry point:** `list_supplier_accounts` (`http`)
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
    participant p0 as list_supplier_accounts
    participant p1 as SupplierQuotaService.list_accounts
    participant p2 as _access
    participant p3 as SupplierQuotaService
    participant p4 as read_access
    participant p5 as SupplierQuotaService.account_view
    participant p6 as SupplierLimitService.hold_ends
    participant p7 as SupplierQuotaService._state_view
    participant p8 as observe_window
    participant p9 as SupplierLimitService.view
    participant p10 as SupplierQuotaService.session_limit
    participant p11 as SupplierQuotaService._worker_view
    participant p12 as next_instance
    participant p13 as default_min_reservation
    participant p14 as SupplierLimitService._cost_view
    participant p15 as SupplierLimitService.active_holds
    participant p16 as month_bounds
    participant p17 as SupplierLimitService.position
    participant p18 as _allocation_view
    participant p19 as internal_authority
    participant p20 as as_utc
    participant p21 as utc_now
    participant p22 as AuthorityError
    participant p23 as SupplierQuotaService._windows
    participant p24 as SupplierLimitService
    participant p25 as SupplierQuotaService._latest_state
    participant p26 as SupplierRunService.flag_counts
    participant p27 as SupplierRunService
    participant p28 as quota_observation
    participant p29 as getattr
    participant p30 as (…).all (backend/app/services/supp…uotaService.list_accounts)
    p0->>p1: SupplierQuotaService.list_accounts
    p0->>p2: _access
    p0->>p3: SupplierQuotaService
    p2->>p4: read_access
    p1->>p5: SupplierQuotaService.account_view
    p5->>p6: SupplierLimitService.hold_ends
    p5->>p7: SupplierQuotaService._state_view
    p5->>p8: observe_window
    p5->>p9: SupplierLimitService.view
    p5->>p10: SupplierQuotaService.session_limit
    p5->>p11: SupplierQuotaService._worker_view
    p7->>p12: next_instance
    p8->>p13: default_min_reservation
    p9->>p14: SupplierLimitService._cost_view
    p9->>p15: SupplierLimitService.active_holds
    p12->>p16: month_bounds
    p14->>p17: SupplierLimitService.position
    p14->>p18: _allocation_view
    p1->>p19: internal_authority
    p5->>p20: as_utc
    p5->>p21: utc_now
    p4->>p22: AuthorityError
    p5->>p23: SupplierQuotaService._windows
    p5->>p24: SupplierLimitService
    p5->>p25: SupplierQuotaService._latest_state
    p5->>p26: SupplierRunService.flag_counts
    p5->>p27: SupplierRunService
    p8->>p28: quota_observation
    p2-->>p29: getattr(request.state, 'authority', None)
    p1-->>p30: (…).all (backend/app/services/supp…uotaService.list_accounts)
```

> Call sequence diagram shows 30 of 212 interactions; 182 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 37 (36 omitted); unresolved 1 of 86 (85 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:internal_authority` | 3 | - | unresolved | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService.list_accounts` | 2 | - | unresolved | 2 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService.list_accounts` | 2 | - | external | 1 |
| `backend/app/utils/time.py:as_utc` | 10 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 13 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 15 | - | external | 2 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService._windows` | 15 | - | unresolved | 4 |
| `backend/app/services/supplier_limit_service.py:SupplierLimitService.hold_ends` | 22 | - | unresolved | 7 |
> Omission summary shows 8 of 62 groups; 54 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 90; effect analysis evaluated: 85, partial: 1, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 86 source steps with known totals: observed: 432, emitted: 429, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_supplier_accounts` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `SupplierQuotaService.list_accounts` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).all (backend/app/services/supp…uotaService.list_accounts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.scalars (backend/app/services/supp…uotaService.list_accounts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/supp…uotaService.list_accounts)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService.account_view` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `as_utc` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `value.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.astimezone` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_supplier_accounts"]
    s2["2. SupplierQuotaService.list_accounts"]
    s3["3. internal_authority"]
    s4["4. db.info.get"]
    s5["5. (…).all (backend/app/services/supp…uotaService.list_accounts)"]
    s6["6. self.db.scalars (backend/app/services/supp…uotaService.list_accounts)"]
    s7["7. select(…).order_by"]
    s8["8. select (backend/app/services/supp…uotaService.list_accounts)"]
    s9["9. SupplierQuotaService.account_view"]
    s10["10. as_utc"]
    s11["11. value.replace"]
    s12["12. value.astimezone"]
    s1 -->|"SupplierQuotaService.list_accounts(access=_access(...))"| s2
    s2 -->|"internal_authority(self.db)"| s3
    s3 -. "db.info.get('authority_internal', False)" .-> s4
    s2 -. "(…).all (backend/app/services/supp…uotaService.list_accounts)(data not statically known)" .-> s5
    s2 -. "self.db.scalars (backend/app/services/supp…uotaService.list_accounts)(...)" .-> s6
    s2 -. "select(…).order_by(SupplierAccount.key)" .-> s7
    s2 -. "select (backend/app/services/supp…uotaService.list_accounts)(SupplierAccount)" .-> s8
    s2 -->|"SupplierQuotaService.account_view(account, access=access)"| s9
    s9 -->|"as_utc(...)"| s10
    s10 -. "value.replace(tzinfo=UTC)" .-> s11
    s10 -. "value.astimezone(UTC)" .-> s12
    b0["mutation windows.append"]
    s9 -. "mutation windows.append" .-> b0
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_quota_service.md"
    click s3 "../modules/app_authority.md"
    click s9 "../modules/supplier_quota_service.md"
    click s10 "../modules/time.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_supplier_accounts` | `request: Request`, `db: Database` | - | - | `...` |
| `SupplierQuotaService.list_accounts` | `access: str` | `self.db` | - | `...` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `(…).all (backend/app/services/supp…uotaService.list_accounts)` | - | - | - | - |
| `self.db.scalars (backend/app/services/supp…uotaService.list_accounts)` | - | - | - | - |
| `select(…).order_by` | - | - | - | - |
| `select (backend/app/services/supp…uotaService.list_accounts)` | - | - | - | - |
| `SupplierQuotaService.account_view` | `account: SupplierAccount`, `access: str`, `now: Optional[datetime]`, `viewer: Optional[AgentActor]` | `WORKER`, `PERCENT`, `PERCENT` | - | `...` |
| `as_utc` | `value: datetime` | `UTC`, `UTC` | - | `value.replace(...)`, `value.astimezone(...)` |
| `value.replace` | - | - | - | - |
| `value.astimezone` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_supplier_accounts | SupplierQuotaService.list_accounts | 103 | `SupplierQuotaService(db).list_accounts(access=_access(...))` |
| SupplierQuotaService.list_accounts | internal_authority | 529 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 197 | `db.info.get('authority_internal', False)` |
| SupplierQuotaService.list_accounts | (…).all (backend/app/services/supp…uotaService.list_accounts) | 530 | `(await self.db.scalars(select(SupplierAccount).order_by(SupplierAccount.key))).all(data not statically known)` |
| SupplierQuotaService.list_accounts | self.db.scalars (backend/app/services/supp…uotaService.list_accounts) | 530 | `self.db.scalars(...)` |
| SupplierQuotaService.list_accounts | select(…).order_by | 530 | `select(SupplierAccount).order_by(SupplierAccount.key)` |
| SupplierQuotaService.list_accounts | select (backend/app/services/supp…uotaService.list_accounts) | 530 | `select(SupplierAccount)` |
| SupplierQuotaService.list_accounts | SupplierQuotaService.account_view | 531 | `self.account_view(account, access=access)` |
| SupplierQuotaService.account_view | as_utc | 449 | `as_utc(...)` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `windows.append` | `SupplierQuotaService.account_view` | 460 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 197 |
| unresolved_call | `SupplierQuotaService.list_accounts` | `(await self.db.scalars(select(SupplierAccount).order_by(SupplierAccount.key))).all` | 530 |
| unresolved_call | `SupplierQuotaService.list_accounts` | `self.db.scalars` | 530 |
| unresolved_call | `SupplierQuotaService.list_accounts` | `select(SupplierAccount).order_by` | 530 |
| external_call | `SupplierQuotaService.list_accounts` | `select` | 530 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| step_limit | `list_supplier_accounts` | `first 12 steps` | 0 |
| truncated_flow | `list_supplier_accounts` | `depth limit` | 0 |

## Behavior

This flow starts at `list_supplier_accounts` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
