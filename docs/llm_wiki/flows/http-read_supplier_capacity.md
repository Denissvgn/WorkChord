# read_supplier_capacity

**Entry point:** `read_supplier_capacity` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [subscription_learning](../modules/subscription_learning.md), and 5 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [subscription_learning](../modules/subscription_learning.md)
- [supplier_accounts](../modules/supplier_accounts.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as read_supplier_capacity
    participant p1 as read_access
    participant p2 as SupplierCapacityService.read
    participant p3 as SupplierCapacityService
    participant p4 as _refuse
    participant p5 as SupplierCapacityService.agent_capacities
    participant p6 as SupplierCapacityService.capacity
    participant p7 as SupplierCapacityService.model_capacities
    participant p8 as SupplierCapacityService._load
    participant p9 as SupplierCapacityService._compute
    participant p10 as SupplierCapacityService._calculate
    participant p11 as SupplierCapacityService._observe
    participant p12 as SupplierCapacityService._own_allocation
    participant p13 as SupplierLimitService.hold_ends
    participant p14 as recent_intervals
    participant p15 as estimate
    participant p16 as SupplierLimitService.agent_positions
    participant p17 as SupplierCapacityService.observe_account
    participant p18 as SupplierCapacityService._observe_allocation
    participant p19 as SupplierCapacityService._model_windows
    participant p20 as month_bounds
    participant p21 as default_min_reservation
    participant p22 as as_utc
    participant p23 as AuthorityError
    participant p24 as utc_now
    participant p25 as internal_authority
    participant p26 as SupplierCapacityService._entry
    participant p27 as SupplierQuotaError
    participant p28 as SupplierCapacityService._actor_account
    participant p29 as getattr
    participant p30 as authority.scopes.intersection
    p0->>p1: read_access
    p0->>p2: SupplierCapacityService.read
    p0->>p3: SupplierCapacityService
    p0->>p4: _refuse
    p2->>p5: SupplierCapacityService.agent_capacities
    p2->>p6: SupplierCapacityService.capacity
    p2->>p7: SupplierCapacityService.model_capacities
    p5->>p8: SupplierCapacityService._load
    p5->>p9: SupplierCapacityService._compute
    p9->>p10: SupplierCapacityService._calculate
    p9->>p11: SupplierCapacityService._observe
    p9->>p12: SupplierCapacityService._own_allocation
    p8->>p13: SupplierLimitService.hold_ends
    p8->>p14: recent_intervals
    p8->>p15: estimate
    p8->>p16: SupplierLimitService.agent_positions
    p11->>p17: SupplierCapacityService.observe_account
    p11->>p18: SupplierCapacityService._observe_allocation
    p10->>p19: SupplierCapacityService._model_windows
    p16->>p20: month_bounds
    p16->>p21: default_min_reservation
    p2->>p22: as_utc
    p1->>p23: AuthorityError
    p2->>p24: utc_now
    p2->>p25: internal_authority
    p2->>p26: SupplierCapacityService._entry
    p2->>p27: SupplierQuotaError
    p2->>p28: SupplierCapacityService._actor_account
    p0-->>p29: getattr(request.state, 'authority', None)
    p1-->>p30: authority.scopes.intersection({...})
```

> Call sequence diagram shows 30 of 409 interactions; 379 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 89 (88 omitted); unresolved 1 of 211 (210 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | - | unresolved | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/utils/time.py:as_utc` | 10 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 13 | - | external | 1 |
| `backend/app/services/supplier_capacity_service.py:SupplierCapacityService.read` | 9 | [backend/app/authority.py](../modules/app_authority.md) | internal | 4 |
| `backend/app/authority.py:internal_authority` | 16 | - | unresolved | 1 |
| `backend/app/services/supplier_capacity_service.py:SupplierCapacityService.read` | 9 | - | unresolved | 41 |
> Omission summary shows 8 of 76 groups; 68 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 110; effect analysis evaluated: 97, partial: 4, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 101 source steps with known totals: observed: 545, emitted: 539, omitted: 6. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `read_supplier_capacity` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `read_access` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `any (backend/app/services/supp…ta_service.py:read_access)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.allows` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierCapacityService.read` | `available` | `partial` | `available` | `22` | `19` | `3` |
| `as_utc` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `value.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `value.astimezone` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. read_supplier_capacity"]
    s2["2. read_access"]
    s3["3. authority.scopes.intersection"]
    s4["4. AuthorityError"]
    s5["5. any (backend/app/services/supp…ta_service.py:read_access)"]
    s6["6. authority.allows"]
    s7["7. AuthorityError"]
    s8["8. getattr"]
    s9["9. SupplierCapacityService.read"]
    s10["10. as_utc"]
    s11["11. value.replace"]
    s12["12. value.astimezone"]
    s1 -->|"read_access(getattr(...), worker_ok=True)"| s2
    s2 -. "authority.scopes.intersection({...})" .-> s3
    s2 -->|"AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')"| s4
    s2 -. "any (backend/app/services/supp…ta_service.py:read_access)(...)" .-> s5
    s2 -. "authority.allows(project_id, 'read')" .-> s6
    s2 -->|"AuthorityError(data not statically known)"| s7
    s1 -. "getattr(request.state, 'authority', None)" .-> s8
    s1 -->|"SupplierCapacityService.read(account_id=account_id, catalog_key=catalog_key, actor_id=actor_id, access=access, viewer_id=...)"| s9
    s9 -->|"as_utc(utc_now(...))"| s10
    s10 -. "value.replace(tzinfo=UTC)" .-> s11
    s10 -. "value.astimezone(UTC)" .-> s12
    b0["mutation models.append"]
    s9 -. "mutation models.append" .-> b0
    b1["mutation pairs.update"]
    s9 -. "mutation pairs.update" .-> b1
    b2["mutation models.append"]
    s9 -. "mutation models.append" .-> b2
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_quota_service.md"
    click s4 "../modules/app_authority.md"
    click s7 "../modules/app_authority.md"
    click s9 "../modules/supplier_capacity_service.md"
    click s10 "../modules/time.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `read_supplier_capacity` | `request: Request`, `db: Database`, `account_id: Optional[int]`, `catalog_key: Optional[str]`, `actor_id: Optional[int]` | - | - | `...` |
| `read_access` | `authority`, `worker_ok: bool` | `FULL`, `WORKER`, `FULL`, `AGENT`, `FULL`, `PERCENT` | - | `FULL`, `WORKER`, `...`, `FULL`, `PERCENT` |
| `authority.scopes.intersection` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `any (backend/app/services/supp…ta_service.py:read_access)` | - | - | - | - |
| `authority.allows` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `getattr` | - | - | - | - |
| `SupplierCapacityService.read` | `account_id: Optional[int]`, `catalog_key: Optional[str]`, `actor_id: Optional[int]`, `access: str`, `viewer_id: Optional[int]` | `WORKER`, `self.db`, `SupplierAccount`, `AgentActor`, `self.db`, `AgentModelCatalogEntry`, `WORKER`, `self.db` | - | `{...}`, `{...}`, `{...}` |
| `as_utc` | `value: datetime` | `UTC`, `UTC` | - | `value.replace(...)`, `value.astimezone(...)` |
| `value.replace` | - | - | - | - |
| `value.astimezone` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| read_supplier_capacity | read_access | 334 | `read_access(getattr(...), worker_ok=True)` |
| read_access | authority.scopes.intersection | 283 | `authority.scopes.intersection({...})` |
| read_access | AuthorityError | 286 | `AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')` |
| read_access | any (backend/app/services/supp…ta_service.py:read_access) | 292 | `any(...)` |
| read_access | authority.allows | 292 | `authority.allows(project_id, 'read')` |
| read_access | AuthorityError | 295 | `AuthorityError(data not statically known)` |
| read_supplier_capacity | getattr | 334 | `getattr(request.state, 'authority', None)` |
| read_supplier_capacity | SupplierCapacityService.read | 336 | `SupplierCapacityService(db).read(account_id=account_id, catalog_key=catalog_key, actor_id=actor_id, access=access, viewer_id=...)` |
| SupplierCapacityService.read | as_utc | 625 | `as_utc(utc_now(...))` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `models.append` | `SupplierCapacityService.read` | 653 |
| mutation | `pairs.update` | `SupplierCapacityService.read` | 680 |
| mutation | `models.append` | `SupplierCapacityService.read` | 692 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `read_access` | `authority.scopes.intersection` | 283 |
| external_call | `read_access` | `any` | 292 |
| unresolved_call | `read_access` | `authority.allows` | 292 |
| external_call | `read_supplier_capacity` | `getattr` | 334 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| step_limit | `read_supplier_capacity` | `first 12 steps` | 0 |
| truncated_flow | `read_supplier_capacity` | `depth limit` | 0 |

## Behavior

This flow starts at `read_supplier_capacity` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
