# workspace_member

**Entry point:** `workspace_member` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_elevation](../modules/admin_elevation.md), [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), and 5 more

**Complete modules touched:**

- [admin_elevation](../modules/admin_elevation.md)
- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as workspace_member
    participant p1 as require_workspace_admin_authority
    participant p2 as require_identity_writes
    participant p3 as end_elevation
    participant p4 as AuthorityError
    participant p5 as _owner_caller
    participant p6 as internal_authority
    participant p7 as _other_enabled_human_owners
    participant p8 as utc_now
    participant p9 as WorkspaceMembership
    participant p10 as CommandAudit
    participant p11 as get_settings
    participant p12 as local_integrity_refusal
    participant p13 as request_integrity_refusal
    participant p14 as is_workspace_admin
    participant p15 as MaintenanceModeError
    participant p16 as Settings
    participant p17 as datetime.now
    participant p18 as db.info.get (backend/app/routers/identity.py:workspace_member)
    participant p19 as db.get
    participant p20 as db.delete
    participant p21 as db.add
    participant p22 as db.flush
    participant p23 as db.info.get (backend/app/authority.py:internal_authority)
    participant p24 as db.scalar
    participant p25 as select(…).select_from(…).join(…).where
    participant p26 as db.execute
    participant p27 as select(…).select_from(…).join
    participant p28 as update(…).where(…).values(…).execution_options
    p0->>p1: require_workspace_admin_authority
    p0->>p2: require_identity_writes
    p0->>p3: end_elevation
    p0->>p4: AuthorityError
    p0->>p5: _owner_caller
    p0->>p6: internal_authority
    p0->>p7: _other_enabled_human_owners
    p0->>p8: utc_now
    p0->>p9: WorkspaceMembership
    p0->>p10: CommandAudit
    p2->>p11: get_settings
    p1->>p12: local_integrity_refusal
    p12->>p13: request_integrity_refusal
    p1->>p14: is_workspace_admin
    p2->>p15: MaintenanceModeError
    p11->>p16: Settings
    p8-->>p17: datetime.now(UTC)
    p0-->>p18: db.info.get (backend/app/routers/identity.py:workspace_member)('authority')
    p0-->>p19: db.get(Principal, principal_id)
    p0-->>p19: db.get(WorkspaceMembership, principal_id)
    p0-->>p20: db.delete(existing)
    p0-->>p21: db.add(WorkspaceMembership(...))
    p0-->>p21: db.add(CommandAudit(...))
    p0-->>p22: db.flush
    p6-->>p23: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p7-->>p24: db.scalar(...)
    p7-->>p25: select(…).select_from(…).join(…).where(..., ..., ..., Principal.enabled.is_(...))
    p3-->>p26: db.execute(...)
    p7-->>p27: select(…).select_from(…).join(Principal, ...)
    p3-->>p28: update(…).where(…).values(…).execution_options(synchronize_session=False)
```

> Call sequence diagram shows 30 of 47 interactions; 17 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 4 (3 omitted); unresolved 13 of 18 (5 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 5 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 2 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 10 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/routers/identity.py:workspace_member` | 1 | [backend/app/authority.py](../modules/app_authority.md) | internal | 3 |
| `backend/app/routers/identity.py:_other_enabled_human_owners` | 23 | - | unresolved | 2 |
| `backend/app/routers/identity.py:_other_enabled_human_owners` | 23 | - | external | 2 |
| `backend/app/routers/identity.py:workspace_member` | 1 | [backend/app/utils/time.py](../modules/time.md) | internal | 1 |
| `backend/app/services/admin_elevation.py:end_elevation` | 41 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 26; effect analysis evaluated: 15, partial: 0, unavailable: 11. Counts include steps omitted from the displayed trace.

Collector observations for 15 source steps with known totals: observed: 55, emitted: 55, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `workspace_member` | `available` | `evaluated` | `available` | `13` | `13` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:workspace_member)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. workspace_member"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. local_integrity_refusal"]
    s5["5. request_integrity_refusal"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get (backend/app/routers/identity.py:workspace_member)"]
    s10["10. require_identity_writes"]
    s11["11. get_settings"]
    s12["12. Settings"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...))"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"local_integrity_refusal(authority)"| s4
    s4 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s5
    s5 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s6
    s5 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s7
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s8
    s1 -. "db.info.get (backend/app/routers/identity.py:workspace_member)('authority')" .-> s9
    s1 -->|"require_identity_writes(data not statically known)"| s10
    s10 -->|"get_settings(data not statically known)"| s11
    s11 -->|"Settings(data not statically known)"| s12
    b0["mutation db.add"]
    s1 -. "mutation db.add" .-> b0
    b1["mutation db.add"]
    s1 -. "mutation db.add" .-> b1
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/app_authority.md"
    click s7 "../modules/app_authority.md"
    click s8 "../modules/app_authority.md"
    click s10 "../modules/identity_service.md"
    click s11 "../modules/config.md"
    click s12 "../modules/config.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `workspace_member` | `principal_id: int`, `data: MembershipChange`, `db: Database` | `Principal`, `WorkspaceMembership`, `WORKSPACE_ADMIN_ROLES`, `WORKSPACE_ADMIN_ROLES` | `existing.role`, `existing.granted_by_principal_id`, `existing.granted_at` | `{...}` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:workspace_member)` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| workspace_member | require_workspace_admin_authority | 462 | `require_workspace_admin_authority(db.info.get(...))` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| workspace_member | db.info.get (backend/app/routers/identity.py:workspace_member) | 462 | `db.info.get('authority')` |
| workspace_member | require_identity_writes | 463 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `workspace_member` | 484 |
| mutation | `db.add` | `workspace_member` | 486 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `workspace_member` | `db.info.get` | 462 |
| step_limit | `workspace_member` | `first 12 steps` | 0 |

## Behavior

This flow starts at `workspace_member` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
