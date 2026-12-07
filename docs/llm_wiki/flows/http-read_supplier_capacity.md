# read_supplier_capacity

**Entry point:** `read_supplier_capacity` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [authority](../modules/authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), and 3 more

**Complete modules touched:**

- [authority](../modules/authority.md)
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
    participant p1 as _access
    participant p2 as SupplierCapacityService.read
    participant p3 as SupplierCapacityService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as SupplierCapacityService.agent_capacities
    participant p7 as SupplierCapacityService.capacity
    participant p8 as SupplierCapacityService.model_capacities
    participant p9 as SupplierCapacityService._load
    participant p10 as SupplierCapacityService._compute
    participant p11 as SupplierCapacityService._calculate
    participant p12 as SupplierLimitService.agent_positions
    participant p13 as month_bounds
    participant p14 as default_min_reservation
    participant p15 as as_utc
    participant p16 as utc_now
    participant p17 as internal_authority
    participant p18 as SupplierCapacityService._entry
    participant p19 as SupplierQuotaError
    participant p20 as SupplierCapacityService._actor_account
    participant p21 as AuthorityError
    participant p22 as SupplierCapacityService._resolve_entries
    participant p23 as SupplierCapacityService._mask
    participant p24 as SupplierLimitService
    participant p25 as SupplierCapacityService._unknown
    participant p26 as _amount
    participant p27 as _applies
    participant p28 as SupplierCapacityService._window_view
    participant p29 as isinstance
    participant p30 as exc.detail
    p0->>p1: _access
    p0->>p2: SupplierCapacityService.read
    p0->>p3: SupplierCapacityService
    p0->>p4: _refuse
    p1->>p5: read_access
    p2->>p6: SupplierCapacityService.agent_capacities
    p2->>p7: SupplierCapacityService.capacity
    p2->>p8: SupplierCapacityService.model_capacities
    p6->>p9: SupplierCapacityService._load
    p6->>p10: SupplierCapacityService._compute
    p10->>p11: SupplierCapacityService._calculate
    p9->>p12: SupplierLimitService.agent_positions
    p12->>p13: month_bounds
    p12->>p14: default_min_reservation
    p2->>p15: as_utc
    p2->>p16: utc_now
    p2->>p17: internal_authority
    p2->>p18: SupplierCapacityService._entry
    p2->>p19: SupplierQuotaError
    p2->>p20: SupplierCapacityService._actor_account
    p5->>p21: AuthorityError
    p8->>p22: SupplierCapacityService._resolve_entries
    p10->>p23: SupplierCapacityService._mask
    p9->>p24: SupplierLimitService
    p11->>p25: SupplierCapacityService._unknown
    p12->>p26: _amount
    p11->>p27: _applies
    p11->>p28: SupplierCapacityService._window_view
    p4-->>p29: isinstance(exc, SupplierQuotaError)
    p4-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 311 interactions; 281 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 68 (67 omitted); unresolved 1 of 169 (168 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | - | unresolved | 2 |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/routers/supplier_accounts.py:_access` | 2 | - | external | 1 |
| `backend/app/utils/time.py:as_utc` | 11 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 14 | - | external | 1 |
| `backend/app/authority.py:internal_authority` | 16 | - | unresolved | 1 |
| `backend/app/services/supplier_capacity_service.py:SupplierCapacityService.read` | 10 | - | unresolved | 41 |
> Omission summary shows 8 of 51 groups; 43 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 75; effect analysis evaluated: 67, partial: 2, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 69 source steps with known totals: observed: 346, emitted: 344, omitted: 2. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `read_supplier_capacity` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `_access` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `read_access` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.allows` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierCapacityService.read` | `available` | `partial` | `available` | `19` | `18` | `1` |
| `as_utc` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `value.replace` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. read_supplier_capacity"]
    s2["2. _access"]
    s3["3. read_access"]
    s4["4. authority.scopes.intersection"]
    s5["5. AuthorityError"]
    s6["6. any"]
    s7["7. authority.allows"]
    s8["8. AuthorityError"]
    s9["9. getattr"]
    s10["10. SupplierCapacityService.read"]
    s11["11. as_utc"]
    s12["12. value.replace"]
    s1 -->|"_access(request)"| s2
    s2 -->|"read_access(getattr(...))"| s3
    s3 -. "authority.scopes.intersection({...})" .-> s4
    s3 -->|"AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')"| s5
    s3 -. "any(...)" .-> s6
    s3 -. "authority.allows(project_id, 'read')" .-> s7
    s3 -->|"AuthorityError(data not statically known)"| s8
    s2 -. "getattr(request.state, 'authority', None)" .-> s9
    s1 -->|"SupplierCapacityService.read(account_id=account_id, catalog_key=catalog_key, actor_id=actor_id, access=access)"| s10
    s10 -->|"as_utc(utc_now(...))"| s11
    s11 -. "value.replace(tzinfo=UTC)" .-> s12
    b0["mutation models.append"]
    s10 -. "mutation models.append" .-> b0
    b1["mutation pairs.update"]
    s10 -. "mutation pairs.update" .-> b1
    b2["mutation models.append"]
    s10 -. "mutation models.append" .-> b2
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_accounts.md"
    click s3 "../modules/supplier_quota_service.md"
    click s5 "../modules/authority.md"
    click s8 "../modules/authority.md"
    click s10 "../modules/supplier_capacity_service.md"
    click s11 "../modules/time.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `read_supplier_capacity` | `request: Request`, `db: Database`, `account_id: Optional[int]`, `catalog_key: Optional[str]`, `actor_id: Optional[int]` | - | - | `...` |
| `_access` | `request: Request` | - | - | `read_access(...)` |
| `read_access` | `authority` | `FULL`, `FULL`, `AGENT`, `FULL`, `PERCENT` | - | `FULL`, `...`, `FULL`, `PERCENT` |
| `authority.scopes.intersection` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `any` | - | - | - | - |
| `authority.allows` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `getattr` | - | - | - | - |
| `SupplierCapacityService.read` | `account_id: Optional[int]`, `catalog_key: Optional[str]`, `actor_id: Optional[int]`, `access: str` | `self.db`, `SupplierAccount`, `AgentActor`, `self.db`, `AgentModelCatalogEntry`, `self.db`, `AgentModelBinding`, `AgentActor` | - | `{...}`, `{...}`, `{...}` |
| `as_utc` | `value: datetime` | `UTC`, `UTC` | - | `value.replace(...)`, `value.astimezone(...)` |
| `value.replace` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| read_supplier_capacity | _access | 289 | `_access(request)` |
| _access | read_access | 50 | `read_access(getattr(...))` |
| read_access | authority.scopes.intersection | 167 | `authority.scopes.intersection({...})` |
| read_access | AuthorityError | 168 | `AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')` |
| read_access | any | 174 | `any(...)` |
| read_access | authority.allows | 174 | `authority.allows(project_id, 'read')` |
| read_access | AuthorityError | 177 | `AuthorityError(data not statically known)` |
| _access | getattr | 50 | `getattr(request.state, 'authority', None)` |
| read_supplier_capacity | SupplierCapacityService.read | 291 | `SupplierCapacityService(db).read(account_id=account_id, catalog_key=catalog_key, actor_id=actor_id, access=access)` |
| SupplierCapacityService.read | as_utc | 485 | `as_utc(utc_now(...))` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `models.append` | `SupplierCapacityService.read` | 508 |
| mutation | `pairs.update` | `SupplierCapacityService.read` | 535 |
| mutation | `models.append` | `SupplierCapacityService.read` | 547 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `read_access` | `authority.scopes.intersection` | 167 |
| external_call | `read_access` | `any` | 174 |
| unresolved_call | `read_access` | `authority.allows` | 174 |
| external_call | `_access` | `getattr` | 50 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| step_limit | `read_supplier_capacity` | `first 12 steps` | 0 |
| truncated_flow | `read_supplier_capacity` | `depth limit` | 0 |

## Behavior

This flow starts at `read_supplier_capacity` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
