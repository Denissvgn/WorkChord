# recover_principal

**Entry point:** `recover_principal` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_maintenance](../modules/app_maintenance.md), [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 4 more

**Complete modules touched:**

- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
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
    participant p0 as recover_principal
    participant p1 as require_workspace_admin_authority
    participant p2 as require_identity_writes
    participant p3 as internal_authority
    participant p4 as AuthorityError
    participant p5 as _owner_caller
    participant p6 as _other_enabled_human_owners
    participant p7 as utc_now
    participant p8 as CommandAudit
    participant p9 as get_settings
    participant p10 as is_workspace_admin
    participant p11 as MaintenanceModeError
    participant p12 as Settings
    participant p13 as update
    participant p14 as db.info.get (backend/app/routers/identity.py:recover_principal)
    participant p15 as db.get
    participant p16 as db.execute
    participant p17 as update(…).where(…).values
    participant p18 as update(…).where
    participant p19 as UserSession.revoked_at.is_
    participant p20 as db.add
    participant p21 as db.flush
    participant p22 as db.info.get (backend/app/authority.py:internal_authority)
    participant p23 as db.scalar
    participant p24 as datetime.now
    participant p25 as select(…).select_from(…).join(…).where
    participant p26 as select(…).select_from(…).join
    participant p27 as select(…).select_from
    participant p28 as select
    participant p29 as func.count
    p0->>p1: require_workspace_admin_authority
    p0->>p2: require_identity_writes
    p0->>p3: internal_authority
    p0->>p4: AuthorityError
    p0->>p5: _owner_caller
    p0->>p6: _other_enabled_human_owners
    p0->>p7: utc_now
    p0->>p8: CommandAudit
    p2->>p9: get_settings
    p1->>p10: is_workspace_admin
    p2->>p11: MaintenanceModeError
    p9->>p12: Settings
    p0-->>p13: update(UserSession)
    p0-->>p14: db.info.get (backend/app/routers/identity.py:recover_principal)('authority')
    p0-->>p15: db.get(Principal, principal_id)
    p0-->>p15: db.get(WorkspaceMembership, principal_id)
    p0-->>p16: db.execute(...)
    p0-->>p17: update(…).where(…).values(revoked_at=utc_now(...), csrf_token=None, elevated_until=None)
    p0-->>p18: update(…).where(..., UserSession.revoked_at.is_(...))
    p0-->>p19: UserSession.revoked_at.is_(None)
    p0-->>p20: db.add(CommandAudit(...))
    p0-->>p21: db.flush
    p3-->>p22: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p6-->>p23: db.scalar(...)
    p7-->>p24: datetime.now(UTC)
    p6-->>p25: select(…).select_from(…).join(…).where(..., ..., ..., Principal.enabled.is_(...))
    p6-->>p26: select(…).select_from(…).join(Principal, ...)
    p6-->>p27: select(…).select_from(WorkspaceMembership)
    p6-->>p28: select(func.count(...))
    p6-->>p29: func.count
```

> Call sequence diagram shows 30 of 36 interactions; 6 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 14 of 15 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 2 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/services/identity_service.py:require_identity_writes` | 7 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/routers/identity.py:recover_principal` | 1 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/routers/identity.py:_other_enabled_human_owners` | 19 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 18; effect analysis evaluated: 10, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 32, emitted: 32, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `recover_principal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:recover_principal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `MaintenanceModeError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |

```mermaid
flowchart LR
    s1["1. recover_principal"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. AuthorityError"]
    s5["5. AuthorityError"]
    s6["6. db.info.get (backend/app/routers/identity.py:recover_principal)"]
    s7["7. require_identity_writes"]
    s8["8. get_settings"]
    s9["9. Settings"]
    s10["10. MaintenanceModeError"]
    s11["11. get_settings"]
    s12["12. internal_authority"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...))"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s4
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s5
    s1 -. "db.info.get (backend/app/routers/identity.py:recover_principal)('authority')" .-> s6
    s1 -->|"require_identity_writes(data not statically known)"| s7
    s7 -->|"get_settings(data not statically known)"| s8
    s8 -->|"Settings(data not statically known)"| s9
    s7 -->|"MaintenanceModeError(operation='identity lifecycle', mode=...)"| s10
    s7 -->|"get_settings(data not statically known)"| s11
    s1 -->|"internal_authority(db)"| s12
    b0["mutation db.add"]
    s1 -. "mutation db.add" .-> b0
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/authority.md"
    click s5 "../modules/authority.md"
    click s7 "../modules/identity_service.md"
    click s8 "../modules/config.md"
    click s9 "../modules/config.md"
    click s10 "../modules/app_maintenance.md"
    click s11 "../modules/config.md"
    click s12 "../modules/authority.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `recover_principal` | `principal_id: int`, `data: PrincipalRecoveryRequest`, `db: Database` | `Principal`, `WorkspaceMembership`, `WORKSPACE_ADMIN_ROLES` | `principal.enabled` | `{...}` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:recover_principal)` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `MaintenanceModeError` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| recover_principal | require_workspace_admin_authority | 662 | `require_workspace_admin_authority(db.info.get(...))` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 127 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 128 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| recover_principal | db.info.get (backend/app/routers/identity.py:recover_principal) | 662 | `db.info.get('authority')` |
| recover_principal | require_identity_writes | 663 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_identity_writes | MaintenanceModeError | 36 | `MaintenanceModeError(operation='identity lifecycle', mode=...)` |
| require_identity_writes | get_settings | 36 | `get_settings(data not statically known)` |
| recover_principal | internal_authority | 665 | `internal_authority(db)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `recover_principal` | 682 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `recover_principal` | `db.info.get` | 662 |
| step_limit | `recover_principal` | `first 12 steps` | 0 |

## Behavior

This flow starts at `recover_principal` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
