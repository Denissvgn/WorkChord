# get_admin_key_usage

**Entry point:** `get_admin_key_usage` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_key_usage](../modules/admin_key_usage.md), [authority](../modules/authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), [routers_identity](../modules/routers_identity.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_admin_key_usage
    participant p1 as require_workspace_admin_authority
    participant p2 as db.info.get (backend/app/routers/identity.py:get_admin_key_usage)
    participant p3 as admin_key_usage
    participant p4 as is_workspace_admin
    participant p5 as internal_authority
    participant p6 as AuthorityError
    participant p7 as db.get
    participant p8 as bool
    participant p9 as get_settings
    participant p10 as db.info.get (backend/app/authority.py:internal_authority)
    participant p11 as Settings
    p0->>p1: require_workspace_admin_authority
    p0-->>p2: db.info.get (backend/app/routers/identity.py:get_admin_key_usage)('authority')
    p0->>p3: admin_key_usage
    p1->>p4: is_workspace_admin
    p3->>p5: internal_authority
    p1->>p6: AuthorityError
    p3-->>p7: db.get(WorkspaceAuthorityState, 1)
    p1->>p6: AuthorityError
    p3-->>p8: bool(...)
    p3->>p9: get_settings
    p5-->>p10: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p9->>p11: Settings
```

> Call sequence diagram shows 12 of 12 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 3 of 3 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 6, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 20, emitted: 20, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_admin_key_usage` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:get_admin_key_usage)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `admin_key_usage` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get (backend/app/authority.py:internal_authority)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `bool` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |

```mermaid
flowchart LR
    s1["1. get_admin_key_usage"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. AuthorityError"]
    s5["5. AuthorityError"]
    s6["6. db.info.get (backend/app/routers/identity.py:get_admin_key_usage)"]
    s7["7. admin_key_usage"]
    s8["8. internal_authority"]
    s9["9. db.info.get (backend/app/authority.py:internal_authority)"]
    s10["10. db.get"]
    s11["11. bool"]
    s12["12. get_settings"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s4
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s5
    s1 -. "db.info.get (backend/app/routers/identity.py:get_admin_key_usage)('authority')" .-> s6
    s1 -->|"admin_key_usage(db)"| s7
    s7 -->|"internal_authority(db)"| s8
    s8 -. "db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)" .-> s9
    s7 -. "db.get(WorkspaceAuthorityState, 1)" .-> s10
    s7 -. "bool(...)" .-> s11
    s7 -->|"get_settings(data not statically known)"| s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/authority.md"
    click s5 "../modules/authority.md"
    click s7 "../modules/admin_key_usage.md"
    click s8 "../modules/authority.md"
    click s12 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_admin_key_usage` | `response: Response`, `db: Database` | - | `response.headers[...]` | `...` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:get_admin_key_usage)` | - | - | - | - |
| `admin_key_usage` | `db` | `WorkspaceAuthorityState` | - | `{...}` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get (backend/app/authority.py:internal_authority)` | - | - | - | - |
| `db.get` | - | - | - | - |
| `bool` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_admin_key_usage | require_workspace_admin_authority | 404 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 127 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 128 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| get_admin_key_usage | db.info.get (backend/app/routers/identity.py:get_admin_key_usage) | 404 | `db.info.get('authority')` |
| get_admin_key_usage | admin_key_usage | 406 | `admin_key_usage(db)` |
| admin_key_usage | internal_authority | 61 | `internal_authority(db)` |
| internal_authority | db.info.get (backend/app/authority.py:internal_authority) | 134 | `db.info.get('authority_internal', False)` |
| admin_key_usage | db.get | 62 | `db.get(WorkspaceAuthorityState, 1)` |
| admin_key_usage | bool | 63 | `bool(...)` |
| admin_key_usage | get_settings | 63 | `get_settings(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_admin_key_usage` | `db.info.get` | 404 |
| unresolved_call | `internal_authority` | `db.info.get` | 134 |
| unresolved_call | `admin_key_usage` | `db.get` | 62 |
| step_limit | `get_admin_key_usage` | `first 12 steps` | 0 |

## Behavior

`GET /api/auth/admin-key-usage` reports whether the static admin key is configured and when, and from what kind of client, it was last used. It needs workspace admin read authority (an owner or operator, the admin key itself, or an agent holding `admin:read`, for which the read is audited and redacted). The key value and the full User-Agent are never stored or returned; only a derived client kind is kept. The response is `no-store` and the read writes nothing.
