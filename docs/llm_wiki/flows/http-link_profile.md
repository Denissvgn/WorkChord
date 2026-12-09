# link_profile

**Entry point:** `link_profile` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 4 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [profile_merge_service](../modules/profile_merge_service.md)
- [routers_identity](../modules/routers_identity.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as link_profile
    participant p1 as require_workspace_admin_authority
    participant p2 as db.info.get (backend/app/routers/identity.py:link_profile)
    participant p3 as require_identity_writes
    participant p4 as internal_authority
    participant p5 as db.get
    participant p6 as AuthorityError
    participant p7 as refuse_merged_profile
    participant p8 as db.scalar
    participant p9 as select(…).where
    participant p10 as select
    participant p11 as db.add
    participant p12 as PrincipalProfileLink
    participant p13 as CommandAudit
    participant p14 as db.flush
    participant p15 as is_workspace_admin
    participant p16 as get_settings
    participant p17 as db.info.get (backend/app/authority.py:internal_authority)
    participant p18 as ProfileMergeRefused
    participant p19 as local_integrity_refusal
    participant p20 as MaintenanceModeError
    participant p21 as request_integrity_refusal
    participant p22 as Settings
    p0->>p1: require_workspace_admin_authority
    p0-->>p2: db.info.get (backend/app/routers/identity.py:link_profile)('authority')
    p0->>p3: require_identity_writes
    p0->>p4: internal_authority
    p0-->>p5: db.get(Principal, principal_id)
    p0-->>p5: db.get(TeamMemberProfile, data.profile_id)
    p0->>p6: AuthorityError
    p0->>p7: refuse_merged_profile
    p0-->>p8: db.scalar(...)
    p0-->>p9: select(…).where(...)
    p0-->>p10: select(PrincipalProfileLink)
    p0->>p6: AuthorityError
    p0-->>p5: db.get(PrincipalProfileLink, principal_id)
    p0-->>p11: db.add(PrincipalProfileLink(...))
    p0->>p12: PrincipalProfileLink
    p0-->>p11: db.add(CommandAudit(...))
    p0->>p13: CommandAudit
    p0-->>p14: db.flush
    p1->>p15: is_workspace_admin
    p3->>p16: get_settings
    p4-->>p17: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p7->>p18: ProfileMergeRefused
    p1->>p19: local_integrity_refusal
    p3->>p20: MaintenanceModeError
    p1->>p6: AuthorityError
    p3->>p16: get_settings
    p19->>p21: request_integrity_refusal
    p16->>p22: Settings
    p21->>p6: AuthorityError
    p21->>p6: AuthorityError
```

> Call sequence diagram shows 30 of 30 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 10 of 10 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 10, partial: 0, unavailable: 10. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 38, emitted: 38, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `link_profile` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:link_profile)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. link_profile"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. local_integrity_refusal"]
    s5["5. request_integrity_refusal"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get (backend/app/routers/identity.py:link_profile)"]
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
    s1 -. "db.info.get (backend/app/routers/identity.py:link_profile)('authority')" .-> s9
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
| `link_profile` | `principal_id: int`, `data: ProfileLinkRequest`, `db: Database` | `Principal`, `PrincipalProfileLink`, `PrincipalProfileLink` | `link.profile_id`, `link.linked_by_principal_id` | `{...}` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:link_profile)` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| link_profile | require_workspace_admin_authority | 539 | `require_workspace_admin_authority(db.info.get(...))` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 281 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 268 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 273 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| link_profile | db.info.get (backend/app/routers/identity.py:link_profile) | 539 | `db.info.get('authority')` |
| link_profile | require_identity_writes | 540 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `link_profile` | 555 |
| mutation | `db.add` | `link_profile` | 557 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `link_profile` | `db.info.get` | 539 |
| step_limit | `link_profile` | `first 12 steps` | 0 |

## Behavior

This flow starts at `link_profile` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
