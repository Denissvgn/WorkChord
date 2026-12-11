# recover_principal

**Entry point:** `recover_principal` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 4 more

**Complete modules touched:**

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
    participant p10 as local_integrity_refusal
    participant p11 as request_integrity_refusal
    participant p12 as is_workspace_admin
    participant p13 as MaintenanceModeError
    participant p14 as Settings
    participant p15 as update
    participant p16 as db.info.get (backend/app/routers/identity.py:recover_principal)
    participant p17 as db.get
    participant p18 as db.execute
    participant p19 as update(…).where(…).values
    participant p20 as update(…).where
    participant p21 as UserSession.revoked_at.is_
    participant p22 as db.add
    participant p23 as db.flush
    participant p24 as db.info.get (backend/app/authority.py:internal_authority)
    participant p25 as db.scalar
    participant p26 as datetime.now
    participant p27 as select(…).select_from(…).join(…).where
    participant p28 as select(…).select_from(…).join
    participant p29 as select(…).select_from
    p0->>p1: require_workspace_admin_authority
    p0->>p2: require_identity_writes
    p0->>p3: internal_authority
    p0->>p4: AuthorityError
    p0->>p5: _owner_caller
    p0->>p6: _other_enabled_human_owners
    p0->>p7: utc_now
    p0->>p8: CommandAudit
    p2->>p9: get_settings
    p1->>p10: local_integrity_refusal
    p10->>p11: request_integrity_refusal
    p1->>p12: is_workspace_admin
    p2->>p13: MaintenanceModeError
    p9->>p14: Settings
    p0-->>p15: update(UserSession)
    p0-->>p16: db.info.get (backend/app/routers/identity.py:recover_principal)('authority')
    p0-->>p17: db.get(Principal, principal_id)
    p0-->>p17: db.get(WorkspaceMembership, principal_id)
    p0-->>p18: db.execute(...)
    p0-->>p19: update(…).where(…).values(revoked_at=utc_now(...), csrf_token=None, elevated_until=None)
    p0-->>p20: update(…).where(..., UserSession.revoked_at.is_(...))
    p0-->>p21: UserSession.revoked_at.is_(None)
    p0-->>p22: db.add(CommandAudit(...))
    p0-->>p23: db.flush
    p3-->>p24: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p6-->>p25: db.scalar(...)
    p7-->>p26: datetime.now(UTC)
    p6-->>p27: select(…).select_from(…).join(…).where(..., ..., ..., Principal.enabled.is_(...))
    p6-->>p28: select(…).select_from(…).join(Principal, ...)
    p6-->>p29: select(…).select_from(WorkspaceMembership)
```

> Call sequence diagram shows 30 of 39 interactions; 9 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 4 (2 omitted); unresolved 14 of 15 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/http_authority.py:request_integrity_refusal` | 5 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/http_authority.py:require_workspace_admin_authority` | 2 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/identity_service.py:require_identity_writes` | 10 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/routers/identity.py:recover_principal` | 1 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/routers/identity.py:_other_enabled_human_owners` | 22 | - | external | 2 |
| `backend/app/routers/identity.py:_other_enabled_human_owners` | 22 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 21; effect analysis evaluated: 12, partial: 0, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 44, emitted: 44, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `recover_principal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:recover_principal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. recover_principal"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. local_integrity_refusal"]
    s5["5. request_integrity_refusal"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get (backend/app/routers/identity.py:recover_principal)"]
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
    s1 -. "db.info.get (backend/app/routers/identity.py:recover_principal)('authority')" .-> s9
    s1 -->|"require_identity_writes(data not statically known)"| s10
    s10 -->|"get_settings(data not statically known)"| s11
    s11 -->|"Settings(data not statically known)"| s12
    b0["mutation db.add"]
    s1 -. "mutation db.add" .-> b0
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
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `recover_principal` | `principal_id: int`, `data: PrincipalRecoveryRequest`, `db: Database` | `Principal`, `WorkspaceMembership`, `WORKSPACE_ADMIN_ROLES` | `principal.enabled` | `{...}` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:recover_principal)` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| recover_principal | require_workspace_admin_authority | 703 | `require_workspace_admin_authority(db.info.get(...))` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| recover_principal | db.info.get (backend/app/routers/identity.py:recover_principal) | 703 | `db.info.get('authority')` |
| recover_principal | require_identity_writes | 704 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `recover_principal` | 723 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `recover_principal` | `db.info.get` | 703 |
| step_limit | `recover_principal` | `first 12 steps` | 0 |

## Behavior

This flow starts at `recover_principal` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
