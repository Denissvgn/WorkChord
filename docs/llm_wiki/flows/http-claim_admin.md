# claim_admin

**Entry point:** `claim_admin` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_key_usage](../modules/admin_key_usage.md), [app_maintenance](../modules/app_maintenance.md), [authority](../modules/authority.md), [config](../modules/config.md), and 6 more

**Complete modules touched:**

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_maintenance](../modules/app_maintenance.md)
- [authority](../modules/authority.md)
- [config](../modules/config.md)
- [demo_mode](../modules/demo_mode.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_identity](../modules/routers_identity.md)
- [security](../modules/security.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as claim_admin
    participant p1 as require_identity_writes
    participant p2 as admin_api_key_is_valid
    participant p3 as AuthorityError
    participant p4 as get_settings
    participant p5 as utc_now
    participant p6 as internal_authority
    participant p7 as admin_key_client_kind
    participant p8 as _enabled_human_admins
    participant p9 as WorkspaceMembership
    participant p10 as CommandAudit
    participant p11 as MaintenanceModeError
    participant p12 as is_demo_admin_key
    participant p13 as same_secret
    participant p14 as Settings
    participant p15 as update
    participant p16 as db.info.get (backend/app/routers/identity.py:claim_admin)
    participant p17 as db.execute
    participant p18 as update(…).where(…).values
    participant p19 as update(…).where
    participant p20 as request.headers.get
    participant p21 as db.get
    participant p22 as db.add
    participant p23 as db.flush
    participant p24 as datetime.now
    participant p25 as db.info.get (backend/app/authority.py:internal_authority)
    participant p26 as (…).strip().lower
    participant p27 as db.scalar
    participant p28 as (…).strip
    p0->>p1: require_identity_writes
    p0->>p2: admin_api_key_is_valid
    p0->>p3: AuthorityError
    p0->>p4: get_settings
    p0->>p5: utc_now
    p0->>p6: internal_authority
    p0->>p7: admin_key_client_kind
    p0->>p8: _enabled_human_admins
    p0->>p9: WorkspaceMembership
    p0->>p10: CommandAudit
    p1->>p11: MaintenanceModeError
    p2->>p12: is_demo_admin_key
    p2->>p13: same_secret
    p4->>p14: Settings
    p0-->>p15: update(WorkspaceAuthorityState)
    p0-->>p16: db.info.get (backend/app/routers/identity.py:claim_admin)('authority')
    p0-->>p17: db.execute(...)
    p0-->>p18: update(…).where(…).values(admin_key_last_used_at=now, admin_key_last_client=admin_key_client_kind(...))
    p0-->>p19: update(…).where(...)
    p0-->>p20: request.headers.get('User-Agent')
    p0-->>p21: db.get(WorkspaceAuthorityState, 1, populate_existing=True)
    p0-->>p21: db.get(WorkspaceMembership, authority.principal_id)
    p0-->>p22: db.add(WorkspaceMembership(...))
    p0-->>p22: db.add(CommandAudit(...))
    p0-->>p23: db.flush
    p5-->>p24: datetime.now(UTC)
    p6-->>p25: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p7-->>p26: (…).strip().lower
    p8-->>p27: db.scalar(...)
    p7-->>p28: (…).strip
```

> Call sequence diagram shows 30 of 50 interactions; 20 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 5 (3 omitted); unresolved 14 of 24 (10 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/identity_service.py:require_identity_writes` | 4 | [backend/app/config.py](../modules/config.md) | internal | 2 |
| `backend/app/routers/identity.py:claim_admin` | 1 | [backend/app/authority.py](../modules/authority.md) | internal | 4 |
| `backend/app/security.py:admin_api_key_is_valid` | 11 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/security.py:same_secret` | 14 | - | external | 1 |
| `backend/app/security.py:same_secret` | 14 | - | unresolved | 2 |
| `backend/app/services/admin_key_usage.py:admin_key_client_kind` | 27 | - | unresolved | 3 |
| `backend/app/routers/identity.py:_enabled_human_admins` | 35 | - | unresolved | 5 |
| `backend/app/routers/identity.py:_enabled_human_admins` | 35 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 13, partial: 0, unavailable: 9. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 42, emitted: 42, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `claim_admin` | `available` | `evaluated` | `available` | `15` | `15` | `0` |
| `db.info.get (backend/app/routers/identity.py:claim_admin)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `require_identity_writes` | `available` | `evaluated` | `available` | `0` | `0` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `MaintenanceModeError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `admin_api_key_is_valid` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. claim_admin"]
    s2["2. db.info.get (backend/app/routers/identity.py:claim_admin)"]
    s3["3. AuthorityError"]
    s4["4. require_identity_writes"]
    s5["5. get_settings"]
    s6["6. Settings"]
    s7["7. MaintenanceModeError"]
    s8["8. get_settings"]
    s9["9. get_settings"]
    s10["10. AuthorityError"]
    s11["11. admin_api_key_is_valid"]
    s12["12. get_settings"]
    s1 -. "db.info.get (backend/app/routers/identity.py:claim_admin)('authority')" .-> s2
    s1 -->|"AuthorityError('signed_in_person_required', 'Sign in with your own account to claim admin access.')"| s3
    s1 -->|"require_identity_writes(data not statically known)"| s4
    s4 -->|"get_settings(data not statically known)"| s5
    s5 -->|"Settings(data not statically known)"| s6
    s4 -->|"MaintenanceModeError(operation='identity lifecycle', mode=...)"| s7
    s4 -->|"get_settings(data not statically known)"| s8
    s1 -->|"get_settings(data not statically known)"| s9
    s1 -->|"AuthorityError('admin_key_not_configured', 'This server has no admin key configured.', 503)"| s10
    s1 -->|"admin_api_key_is_valid(data.admin_key)"| s11
    s11 -->|"get_settings(data not statically known)"| s12
    b0["mutation db.add"]
    s1 -. "mutation db.add" .-> b0
    b1["mutation db.add"]
    s1 -. "mutation db.add" .-> b1
    click s1 "../modules/routers_identity.md"
    click s3 "../modules/authority.md"
    click s4 "../modules/identity_service.md"
    click s5 "../modules/config.md"
    click s6 "../modules/config.md"
    click s7 "../modules/app_maintenance.md"
    click s8 "../modules/config.md"
    click s9 "../modules/config.md"
    click s10 "../modules/authority.md"
    click s11 "../modules/security.md"
    click s12 "../modules/config.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `claim_admin` | `data: AdminClaim`, `request: Request`, `response: Response`, `db: Database` | `ADMIN_ALREADY_PRESENT`, `WorkspaceAuthorityState`, `WorkspaceMembership` | `response.headers[...]`, `existing.role`, `existing.granted_by_principal_id`, `existing.granted_at`, `state.bootstrap_principal_id` | `{...}` |
| `db.info.get (backend/app/routers/identity.py:claim_admin)` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `require_identity_writes` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `MaintenanceModeError` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `get_settings` | - | - | - | `Settings(...)` |
| `AuthorityError` | - | - | - | - |
| `admin_api_key_is_valid` | `api_key: Optional[str]` | - | - | `False`, `False`, `same_secret(...)` |
| `get_settings` | - | - | - | `Settings(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| claim_admin | db.info.get (backend/app/routers/identity.py:claim_admin) | 364 | `db.info.get('authority')` |
| claim_admin | AuthorityError | 366 | `AuthorityError('signed_in_person_required', 'Sign in with your own account to claim admin access.')` |
| claim_admin | require_identity_writes | 367 | `require_identity_writes(data not statically known)` |
| require_identity_writes | get_settings | 35 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_identity_writes | MaintenanceModeError | 36 | `MaintenanceModeError(operation='identity lifecycle', mode=...)` |
| require_identity_writes | get_settings | 36 | `get_settings(data not statically known)` |
| claim_admin | get_settings | 368 | `get_settings(data not statically known)` |
| claim_admin | AuthorityError | 369 | `AuthorityError('admin_key_not_configured', 'This server has no admin key configured.', 503)` |
| claim_admin | admin_api_key_is_valid | 370 | `admin_api_key_is_valid(data.admin_key)` |
| admin_api_key_is_valid | get_settings | 24 | `get_settings(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `db.add` | `claim_admin` | 386 |
| mutation | `db.add` | `claim_admin` | 393 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `claim_admin` | `db.info.get` | 364 |
| step_limit | `claim_admin` | `first 12 steps` | 0 |

## Behavior

`POST /api/auth/admin-claim` lets a signed-in person become the workspace owner on a server where no person administers the workspace yet. The caller must be a human with a full, writable session; the admin key travels in the JSON body, never in the `X-Admin-API-Key` header, so the request carries one identity. It is refused with `admin_key_not_configured` (503) when the server has no admin key and `admin_key_invalid` for a wrong key.

Recording the key's use (time and client kind derived from the User-Agent) updates the workspace authority state row first, which also serializes concurrent claims. While any enabled human holds the owner or operator role the claim is refused with `admin_already_present` (409). Otherwise the caller's workspace membership becomes `owner` (granted by the operator principal), the bootstrap principal is set if it was empty, and one `workspace_admin_claimed` command-audit row records the previous role. The response is `no-store`.
