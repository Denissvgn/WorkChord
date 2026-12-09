# list_supplier_runs

**Entry point:** `list_supplier_runs` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_accounts](../modules/supplier_accounts.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [models_supplier_quota](../modules/models_supplier_quota.md)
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
    participant p0 as list_supplier_runs
    participant p1 as SupplierRunService.list_runs
    participant p2 as _access
    participant p3 as SupplierRunService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as SupplierRunService.sweep
    participant p7 as lock_supplier_account
    participant p8 as SupplierRunService._sweep
    participant p9 as SupplierRunService._after_change
    participant p10 as SupplierLimitService.after_change
    participant p11 as SupplierRunService._book
    participant p12 as SupplierRunService.refresh_estimates
    participant p13 as SupplierRunService._in_flight
    participant p14 as SupplierRunService._state_at
    participant p15 as SupplierLimitService._sync_holds
    participant p16 as SupplierLimitService._cost_notices
    participant p17 as _json
    participant p18 as AuthorityError
    participant p19 as internal_authority
    participant p20 as utc_now
    participant p21 as SupplierLimitService
    participant p22 as as_utc
    participant p23 as _amount
    participant p24 as SupplierRunService._applies
    participant p25 as SupplierLimitService.position
    participant p26 as SupplierLimitService._notice
    participant p27 as SupplierDispatchHold
    participant p28 as isinstance (backend/app/routers/supplier_accounts.py:_refuse)
    participant p29 as self.quota._account
    participant p30 as getattr
    p0->>p1: SupplierRunService.list_runs
    p0->>p2: _access
    p0->>p3: SupplierRunService
    p0->>p4: _refuse
    p2->>p5: read_access
    p1->>p6: SupplierRunService.sweep
    p6->>p7: lock_supplier_account
    p6->>p8: SupplierRunService._sweep
    p6->>p9: SupplierRunService._after_change
    p9->>p10: SupplierLimitService.after_change
    p8->>p11: SupplierRunService._book
    p8->>p12: SupplierRunService.refresh_estimates
    p12->>p13: SupplierRunService._in_flight
    p11->>p14: SupplierRunService._state_at
    p10->>p15: SupplierLimitService._sync_holds
    p10->>p16: SupplierLimitService._cost_notices
    p11->>p17: _json
    p1->>p18: AuthorityError
    p1->>p19: internal_authority
    p6->>p20: utc_now
    p9->>p21: SupplierLimitService
    p8->>p22: as_utc
    p11->>p23: _amount
    p12->>p24: SupplierRunService._applies
    p16->>p25: SupplierLimitService.position
    p16->>p26: SupplierLimitService._notice
    p15->>p27: SupplierDispatchHold
    p4-->>p28: isinstance (backend/app/routers/supplier_accounts.py:_refuse)(exc, SupplierQuotaError)
    p1-->>p29: self.quota._account(account_id)
    p2-->>p30: getattr(request.state, 'authority', None)
```

> Call sequence diagram shows 30 of 202 interactions; 172 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 41 (39 omitted); unresolved 1 of 111 (110 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:internal_authority` | 4 | - | unresolved | 1 |
| `backend/app/services/supplier_run_service.py:SupplierRunService.sweep` | 7 | - | unresolved | 2 |
| `backend/app/services/supplier_run_service.py:SupplierRunService.sweep` | 7 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/supplier_quota_service.py:lock_supplier_account` | 10 | - | unresolved | 12 |
| `backend/app/services/supplier_quota_service.py:lock_supplier_account` | 10 | - | external | 4 |
| `backend/app/services/supplier_quota_service.py:lock_supplier_account` | 10 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/utils/time.py:utc_now` | 28 | - | external | 1 |
| `backend/app/services/supplier_run_service.py:SupplierRunService._sweep` | 30 | - | unresolved | 7 |
> Omission summary shows 8 of 47 groups; 39 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 51; effect analysis evaluated: 44, partial: 1, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 45 source steps with known totals: observed: 282, emitted: 272, omitted: 10. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_supplier_runs` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `SupplierRunService.list_runs` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.quota._account` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierRunService.sweep` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.flush (backend/app/services/supp…:SupplierRunService.sweep)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `lock_supplier_account` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.flush` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_supplier_runs"]
    s2["2. SupplierRunService.list_runs"]
    s3["3. AuthorityError"]
    s4["4. internal_authority"]
    s5["5. db.info.get"]
    s6["6. self.quota._account"]
    s7["7. SupplierRunService.sweep"]
    s8["8. self.db.flush (backend/app/services/supp…:SupplierRunService.sweep)"]
    s9["9. internal_authority"]
    s10["10. lock_supplier_account"]
    s11["11. db.flush"]
    s12["12. db.scalar"]
    s1 -->|"SupplierRunService.list_runs(account_id, access=_access(...), before_id=before_id, limit=limit, flag=flag)"| s2
    s2 -->|"AuthorityError('run_charges_read_not_permitted', 'Run charges are visible to operators and PM agents.')"| s3
    s2 -->|"internal_authority(self.db)"| s4
    s4 -. "db.info.get('authority_internal', False)" .-> s5
    s2 -. "self.quota._account(account_id)" .-> s6
    s2 -->|"SupplierRunService.sweep(account_id)"| s7
    s7 -. "self.db.flush (backend/app/services/supp…:SupplierRunService.sweep)(data not statically known)" .-> s8
    s7 -->|"internal_authority(self.db)"| s9
    s7 -->|"lock_supplier_account(self.db, account_id)"| s10
    s10 -. "db.flush(data not statically known)" .-> s11
    s10 -. "db.scalar(...)" .-> s12
    b0["mutation items.append"]
    s2 -. "mutation items.append" .-> b0
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_run_service.md"
    click s3 "../modules/app_authority.md"
    click s4 "../modules/app_authority.md"
    click s7 "../modules/supplier_run_service.md"
    click s9 "../modules/app_authority.md"
    click s10 "../modules/supplier_quota_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_supplier_runs` | `account_id: int`, `request: Request`, `db: Database`, `before_id: Optional[int]`, `limit: int`, `flag: Optional[Literal['none', 'unmeasured', 'unreported', 'partial', 'unconvertible']]` | - | - | `...` |
| `SupplierRunService.list_runs` | `account_id: int`, `access: str`, `before_id: Optional[int]`, `limit: int`, `flag: Optional[str]` | `PERCENT`, `self.db`, `self.db`, `SupplierRunCharge`, `SupplierRunCharge`, `SupplierRunCharge` | - | `{...}` |
| `AuthorityError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get` | - | - | - | - |
| `self.quota._account` | - | - | - | - |
| `SupplierRunService.sweep` | `account_id: int` | `self.db`, `self.db` | - | - |
| `self.db.flush (backend/app/services/supp…:SupplierRunService.sweep)` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `lock_supplier_account` | `db`, `account_id: int` | - | - | `account` |
| `db.flush` | - | - | - | - |
| `db.scalar` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_supplier_runs | SupplierRunService.list_runs | 270 | `SupplierRunService(db).list_runs(account_id, access=_access(...), before_id=before_id, limit=limit, flag=flag)` |
| SupplierRunService.list_runs | AuthorityError | 637 | `AuthorityError('run_charges_read_not_permitted', 'Run charges are visible to operators and PM agents.')` |
| SupplierRunService.list_runs | internal_authority | 639 | `internal_authority(self.db)` |
| internal_authority | db.info.get | 160 | `db.info.get('authority_internal', False)` |
| SupplierRunService.list_runs | self.quota._account | 640 | `self.quota._account(account_id)` |
| SupplierRunService.list_runs | SupplierRunService.sweep | 641 | `self.sweep(account_id)` |
| SupplierRunService.sweep | self.db.flush (backend/app/services/supp…:SupplierRunService.sweep) | 616 | `self.db.flush(data not statically known)` |
| SupplierRunService.sweep | internal_authority | 617 | `internal_authority(self.db)` |
| SupplierRunService.sweep | lock_supplier_account | 618 | `lock_supplier_account(self.db, account_id)` |
| lock_supplier_account | db.flush | 149 | `db.flush(data not statically known)` |
| lock_supplier_account | db.scalar | 151 | `db.scalar(...)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `items.append` | `SupplierRunService.list_runs` | 668 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `internal_authority` | `db.info.get` | 160 |
| unresolved_call | `SupplierRunService.list_runs` | `self.quota._account` | 640 |
| unresolved_call | `SupplierRunService.sweep` | `self.db.flush` | 616 |
| unresolved_call | `lock_supplier_account` | `db.flush` | 149 |
| unresolved_call | `lock_supplier_account` | `db.scalar` | 151 |
| step_limit | `list_supplier_runs` | `first 12 steps` | 0 |
| truncated_flow | `list_supplier_runs` | `depth limit` | 0 |

## Behavior

This flow starts at `list_supplier_runs` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
