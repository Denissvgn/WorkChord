# resolve_supplier_account

**Entry point:** `resolve_supplier_account` (`http`)
**Source:** [supplier_accounts](../modules/supplier_accounts.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [supplier_accounts](../modules/supplier_accounts.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as resolve_supplier_account
    participant p1 as _access
    participant p2 as SupplierQuotaService.resolve
    participant p3 as SupplierQuotaService
    participant p4 as _refuse
    participant p5 as read_access
    participant p6 as SupplierQuotaService.session_limit
    participant p7 as SupplierQuotaError
    participant p8 as internal_authority
    participant p9 as as_utc
    participant p10 as AuthorityError
    participant p11 as utc_now
    participant p12 as isinstance
    participant p13 as self.db.get
    participant p14 as getattr
    participant p15 as HTTPException
    participant p16 as exc.detail
    participant p17 as LookupError
    participant p18 as str
    participant p19 as catalog_key.strip().lower
    participant p20 as catalog_key.strip
    participant p21 as self.db.scalar
    participant p22 as select(…).where
    participant p23 as select
    participant p24 as (…).all
    participant p25 as self.db.execute
    participant p26 as select(…).join(…).join(…).where(…).group_by(…).order_by
    p0->>p1: _access
    p0->>p2: SupplierQuotaService.resolve
    p0->>p3: SupplierQuotaService
    p0->>p4: _refuse
    p1->>p5: read_access
    p2->>p6: SupplierQuotaService.session_limit
    p2->>p7: SupplierQuotaError
    p2->>p8: internal_authority
    p6->>p9: as_utc
    p5->>p10: AuthorityError
    p6->>p11: utc_now
    p4-->>p12: isinstance(exc, SupplierQuotaError)
    p2-->>p13: self.db.get(AgentActor, actor_id)
    p1-->>p14: getattr(request.state, 'authority', None)
    p4-->>p15: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p4-->>p16: exc.detail
    p2-->>p17: LookupError('Agent actor not found')
    p4-->>p12: isinstance(exc, LookupError)
    p2-->>p13: self.db.get(SupplierAccount, actor.supplier_account_id)
    p4-->>p15: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p4-->>p18: str(exc)
    p2-->>p19: catalog_key.strip().lower
    p2-->>p20: catalog_key.strip
    p2-->>p21: self.db.scalar(...)
    p2-->>p22: select(…).where(...)
    p2-->>p23: select(AgentModelCatalogEntry)
    p2-->>p17: LookupError('Catalog entry not found')
    p2-->>p24: (…).all
    p2-->>p25: self.db.execute(...)
    p2-->>p26: select(…).join(…).join(…).where(…).group_by(…).order_by(SupplierAccount.key)
```

> Call sequence diagram shows 30 of 48 interactions; 18 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 9 of 14 (5 omitted); unresolved 10 of 21 (11 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | - | unresolved | 2 |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:read_access` | 3 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 12 | - | unresolved | 1 |
| `backend/app/utils/time.py:as_utc` | 18 | - | unresolved | 2 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService.session_limit` | 17 | [backend/app/utils/time.py](../modules/time.md) | internal | 1 |
| `backend/app/utils/time.py:utc_now` | 22 | - | external | 1 |
| `backend/app/services/supplier_quota_service.py:SupplierQuotaService.resolve` | 10 | - | unresolved | 6 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 10, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 52, emitted: 52, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `resolve_supplier_account` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `_access` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `read_access` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `authority.scopes.intersection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `any` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `authority.allows` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `SupplierQuotaService.resolve` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `SupplierQuotaError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. resolve_supplier_account"]
    s2["2. _access"]
    s3["3. read_access"]
    s4["4. authority.scopes.intersection"]
    s5["5. AuthorityError"]
    s6["6. any"]
    s7["7. authority.allows"]
    s8["8. AuthorityError"]
    s9["9. getattr"]
    s10["10. SupplierQuotaService.resolve"]
    s11["11. SupplierQuotaError"]
    s12["12. internal_authority"]
    s1 -->|"_access(request)"| s2
    s2 -->|"read_access(getattr(...))"| s3
    s3 -. "authority.scopes.intersection({...})" .-> s4
    s3 -->|"AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')"| s5
    s3 -. "any(...)" .-> s6
    s3 -. "authority.allows(project_id, 'read')" .-> s7
    s3 -->|"AuthorityError(data not statically known)"| s8
    s2 -. "getattr(request.state, 'authority', None)" .-> s9
    s1 -->|"SupplierQuotaService.resolve(actor_id=actor_id, catalog_key=catalog_key)"| s10
    s10 -->|"SupplierQuotaError('supplier_resolution_target', 'Name exactly one actor or catalog key.', 422)"| s11
    s10 -->|"internal_authority(self.db)"| s12
    click s1 "../modules/supplier_accounts.md"
    click s2 "../modules/supplier_accounts.md"
    click s3 "../modules/supplier_quota_service.md"
    click s5 "../modules/app_authority.md"
    click s8 "../modules/app_authority.md"
    click s10 "../modules/supplier_quota_service.md"
    click s11 "../modules/supplier_quota_service.md"
    click s12 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `resolve_supplier_account` | `request: Request`, `db: Database`, `actor_id: Optional[int]`, `catalog_key: Optional[str]` | - | - | `...` |
| `_access` | `request: Request` | - | - | `read_access(...)` |
| `read_access` | `authority`, `worker_ok: bool` | `FULL`, `WORKER`, `FULL`, `AGENT`, `FULL`, `PERCENT` | - | `FULL`, `WORKER`, `...`, `FULL`, `PERCENT` |
| `authority.scopes.intersection` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `any` | - | - | - | - |
| `authority.allows` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `getattr` | - | - | - | - |
| `SupplierQuotaService.resolve` | `actor_id: Optional[int]`, `catalog_key: Optional[str]` | `self.db`, `AgentActor`, `SupplierAccount`, `AgentModelCatalogEntry` | - | `{...}`, `{...}`, `{...}`, `{...}` |
| `SupplierQuotaError` | - | - | - | - |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| resolve_supplier_account | _access | 109 | `_access(request)` |
| _access | read_access | 62 | `read_access(getattr(...))` |
| read_access | authority.scopes.intersection | 190 | `authority.scopes.intersection({...})` |
| read_access | AuthorityError | 193 | `AuthorityError('agent_scope_required', 'Reading supplier accounts needs planning:read or team:read.')` |
| read_access | any | 199 | `any(...)` |
| read_access | authority.allows | 199 | `authority.allows(project_id, 'read')` |
| read_access | AuthorityError | 202 | `AuthorityError(data not statically known)` |
| _access | getattr | 62 | `getattr(request.state, 'authority', None)` |
| resolve_supplier_account | SupplierQuotaService.resolve | 111 | `SupplierQuotaService(db).resolve(actor_id=actor_id, catalog_key=catalog_key)` |
| SupplierQuotaService.resolve | SupplierQuotaError | 470 | `SupplierQuotaError('supplier_resolution_target', 'Name exactly one actor or catalog key.', 422)` |
| SupplierQuotaService.resolve | internal_authority | 471 | `internal_authority(self.db)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `read_access` | `authority.scopes.intersection` | 190 |
| external_call | `read_access` | `any` | 199 |
| unresolved_call | `read_access` | `authority.allows` | 199 |
| external_call | `_access` | `getattr` | 62 |
| step_limit | `resolve_supplier_account` | `first 12 steps` | 0 |

## Behavior

This flow starts at `resolve_supplier_account` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
