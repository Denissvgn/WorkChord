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
    participant p11 as SupplierCapacityService._own_allocation
    participant p12 as SupplierLimitService.agent_positions
    participant p13 as month_bounds
    participant p14 as default_min_reservation
    participant p15 as as_utc
    participant p16 as AuthorityError
    participant p17 as utc_now
    participant p18 as internal_authority
    participant p19 as SupplierCapacityService._entry
    participant p20 as SupplierQuotaError
    participant p21 as SupplierCapacityService._actor_account
    participant p22 as SupplierCapacityService._resolve_entries
    participant p23 as SupplierCapacityService._mask
    participant p24 as SupplierLimitService
    participant p25 as SupplierCapacityService._unknown
    participant p26 as _amount
    participant p27 as _applies
    participant p28 as SupplierCapacityService._window_view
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
    p9->>p11: SupplierCapacityService._own_allocation
    p8->>p12: SupplierLimitService.agent_positions
    p12->>p13: month_bounds
    p12->>p14: default_min_reservation
    p2->>p15: as_utc
    p1->>p16: AuthorityError
    p2->>p17: utc_now
    p2->>p18: internal_authority
    p2->>p19: SupplierCapacityService._entry
    p2->>p20: SupplierQuotaError
    p2->>p21: SupplierCapacityService._actor_account
    p7->>p22: SupplierCapacityService._resolve_entries
    p9->>p23: SupplierCapacityService._mask
    p8->>p24: SupplierLimitService
    p10->>p25: SupplierCapacityService._unknown
    p11->>p26: _amount
    p10->>p27: _applies
    p10->>p28: SupplierCapacityService._window_view
    p0-->>p29: getattr(request.state, 'authority', None)
    p1-->>p30: authority.scopes.intersection({...})
```

> Call sequence diagram shows 30 of 324 interactions; 294 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 71 (70 omitted); unresolved 1 of 175 (174 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | - | unresolved | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 2 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/utils/time.py:as_utc` | 10 | - | unresolved | 2 |
| `backend/app/utils/time.py:utc_now` | 13 | - | external | 1 |
| `backend/app/services/supplier_capacity_service.py:SupplierCapacityService.read` | 9 | [backend/app/authority.py](../modules/authority.md) | internal | 4 |
| `backend/app/authority.py:internal_authority` | 16 | - | unresolved | 1 |
| `backend/app/services/supplier_capacity_service.py:SupplierCapacityService.read` | 9 | - | unresolved | 41 |
> Omission summary shows 8 of 56 groups; 48 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 79; effect analysis evaluated: 70, partial: 2, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 72 source steps with known totals: observed: 381, emitted: 377, omitted: 4. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `read_supplier_capacity` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `read_access` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s5["5. any"]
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
    s2 -. "any(...)" .-> s5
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
    click s4 "../modules/authority.md"
    click s7 "../modules/authority.md"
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
| `any` | - | - | - | - |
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
| read_supplier_capacity | read_access | 289 | `read_access(getattr(...), worker_ok=True)` |
| read_access | authority.scopes.intersection | 168 | `authority.scopes.intersection({...})` |
| read_access | AuthorityError | 171 | `AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')` |
| read_access | any | 177 | `any(...)` |
| read_access | authority.allows | 177 | `authority.allows(project_id, 'read')` |
| read_access | AuthorityError | 180 | `AuthorityError(data not statically known)` |
| read_supplier_capacity | getattr | 289 | `getattr(request.state, 'authority', None)` |
| read_supplier_capacity | SupplierCapacityService.read | 291 | `SupplierCapacityService(db).read(account_id=account_id, catalog_key=catalog_key, actor_id=actor_id, access=access, viewer_id=...)` |
| SupplierCapacityService.read | as_utc | 512 | `as_utc(utc_now(...))` |
| as_utc | value.replace | 24 | `value.replace(tzinfo=UTC)` |
| as_utc | value.astimezone | 25 | `value.astimezone(UTC)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `models.append` | `SupplierCapacityService.read` | 540 |
| mutation | `pairs.update` | `SupplierCapacityService.read` | 567 |
| mutation | `models.append` | `SupplierCapacityService.read` | 579 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `read_access` | `authority.scopes.intersection` | 168 |
| external_call | `read_access` | `any` | 177 |
| unresolved_call | `read_access` | `authority.allows` | 177 |
| external_call | `read_supplier_capacity` | `getattr` | 289 |
| unresolved_call | `as_utc` | `value.replace` | 24 |
| unresolved_call | `as_utc` | `value.astimezone` | 25 |
| step_limit | `read_supplier_capacity` | `first 12 steps` | 0 |
| truncated_flow | `read_supplier_capacity` | `depth limit` | 0 |

## Behavior

`GET /api/supplier-capacity` returns what each catalog model, and each agent bound to it, can still take, with every input of the calculation, optionally filtered by account, catalog key or actor. Available units are the smallest remainder of the windows that apply to the model, capped by the agent's allocation where one exists; available hours divide them by the model's consumption weight (measured median of recent samples, or a person-entered weight). No account or measurement reads `unknown` and no weight reads `learning`, never zero.

Visibility follows `read_access`: operators see everything, PM agents amounts, people percentages, and an agent without a planning or team scope only its own capacity, with the account total hidden. The read writes nothing.
