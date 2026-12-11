# get_admin_key_usage

**Entry point:** `get_admin_key_usage` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [admin_key_usage](../modules/admin_key_usage.md), [app_authority](../modules/app_authority.md), [config](../modules/config.md), [http_authority](../modules/http_authority.md), and 1 more

**Complete modules touched:**

- [admin_key_usage](../modules/admin_key_usage.md)
- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [http_authority](../modules/http_authority.md)
- [routers_identity](../modules/routers_identity.md)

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
    participant p6 as local_integrity_refusal
    participant p7 as db.get
    participant p8 as AuthorityError
    participant p9 as bool
    participant p10 as get_settings
    participant p11 as request_integrity_refusal
    participant p12 as db.info.get (backend/app/authority.py:internal_authority)
    participant p13 as Settings
    p0->>p1: require_workspace_admin_authority
    p0-->>p2: db.info.get (backend/app/routers/identity.py:get_admin_key_usage)('authority')
    p0->>p3: admin_key_usage
    p1->>p4: is_workspace_admin
    p3->>p5: internal_authority
    p1->>p6: local_integrity_refusal
    p3-->>p7: db.get(WorkspaceAuthorityState, 1)
    p1->>p8: AuthorityError
    p3-->>p9: bool(...)
    p3->>p10: get_settings
    p6->>p11: request_integrity_refusal
    p5-->>p12: db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)
    p10->>p13: Settings
    p11->>p8: AuthorityError
    p11->>p8: AuthorityError
```

> Call sequence diagram shows 15 of 15 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 3 of 3 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 12; effect analysis evaluated: 8, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 32, emitted: 32, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_admin_key_usage` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get (backend/app/routers/identity.py:get_admin_key_usage)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `admin_key_usage` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `internal_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `db.info.get (backend/app/authority.py:internal_authority)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_admin_key_usage"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. local_integrity_refusal"]
    s5["5. request_integrity_refusal"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get (backend/app/routers/identity.py:get_admin_key_usage)"]
    s10["10. admin_key_usage"]
    s11["11. internal_authority"]
    s12["12. db.info.get (backend/app/authority.py:internal_authority)"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"local_integrity_refusal(authority)"| s4
    s4 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s5
    s5 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s6
    s5 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s7
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s8
    s1 -. "db.info.get (backend/app/routers/identity.py:get_admin_key_usage)('authority')" .-> s9
    s1 -->|"admin_key_usage(db)"| s10
    s10 -->|"internal_authority(db)"| s11
    s11 -. "db.info.get (backend/app/authority.py:internal_authority)('authority_internal', False)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/app_authority.md"
    click s7 "../modules/app_authority.md"
    click s8 "../modules/app_authority.md"
    click s10 "../modules/admin_key_usage.md"
    click s11 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_admin_key_usage` | `response: Response`, `db: Database` | - | `response.headers[...]` | `...` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get (backend/app/routers/identity.py:get_admin_key_usage)` | - | - | - | - |
| `admin_key_usage` | `db` | `WorkspaceAuthorityState` | - | `{...}` |
| `internal_authority` | `db` | - | `db.info[...]`, `db.info[...]` | - |
| `db.info.get (backend/app/authority.py:internal_authority)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_admin_key_usage | require_workspace_admin_authority | 422 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 125 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 129 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 294 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 281 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 286 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 130 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| get_admin_key_usage | db.info.get (backend/app/routers/identity.py:get_admin_key_usage) | 422 | `db.info.get('authority')` |
| get_admin_key_usage | admin_key_usage | 424 | `admin_key_usage(db)` |
| admin_key_usage | internal_authority | 61 | `internal_authority(db)` |
| internal_authority | db.info.get (backend/app/authority.py:internal_authority) | 172 | `db.info.get('authority_internal', False)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_admin_key_usage` | `db.info.get` | 422 |
| unresolved_call | `internal_authority` | `db.info.get` | 172 |
| step_limit | `get_admin_key_usage` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_admin_key_usage` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
