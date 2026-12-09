# list_principals

**Entry point:** `list_principals` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [http_authority](../modules/http_authority.md), [routers_identity](../modules/routers_identity.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_principals
    participant p1 as require_workspace_admin_authority
    participant p2 as db.info.get
    participant p3 as (…).all
    participant p4 as db.execute
    participant p5 as select(…).outerjoin(…).order_by(…).limit
    participant p6 as select(…).outerjoin(…).order_by
    participant p7 as select(…).outerjoin
    participant p8 as select
    participant p9 as is_workspace_admin
    participant p10 as local_integrity_refusal
    participant p11 as AuthorityError
    participant p12 as request_integrity_refusal
    p0->>p1: require_workspace_admin_authority
    p0-->>p2: db.info.get('authority')
    p0-->>p3: (…).all
    p0-->>p4: db.execute(...)
    p0-->>p5: select(…).outerjoin(…).order_by(…).limit(limit)
    p0-->>p6: select(…).outerjoin(…).order_by(Principal.id)
    p0-->>p7: select(…).outerjoin(WorkspaceMembership, ...)
    p0-->>p8: select(Principal, WorkspaceMembership)
    p1->>p9: is_workspace_admin
    p1->>p10: local_integrity_refusal
    p1->>p11: AuthorityError
    p10->>p12: request_integrity_refusal
    p12->>p11: AuthorityError
    p12->>p11: AuthorityError
```

> Call sequence diagram shows 14 of 14 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 5, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 24, emitted: 24, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_principals` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `local_integrity_refusal` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `request_integrity_refusal` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).order_by(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_principals"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. local_integrity_refusal"]
    s5["5. request_integrity_refusal"]
    s6["6. AuthorityError"]
    s7["7. AuthorityError"]
    s8["8. AuthorityError"]
    s9["9. db.info.get"]
    s10["10. (…).all"]
    s11["11. db.execute"]
    s12["12. select(…).outerjoin(…).order_by(…).limit"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"local_integrity_refusal(authority)"| s4
    s4 -->|"request_integrity_refusal(reason, origin, own_origin=True)"| s5
    s5 -->|"AuthorityError('request_integrity_required', ..., extra={...})"| s6
    s5 -->|"AuthorityError('request_integrity_required', #34;This change did not carry your session's request token. Reload your session before submitting it.#34;, extra={...})"| s7
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s8
    s1 -. "db.info.get('authority')" .-> s9
    s1 -. "(…).all(data not statically known)" .-> s10
    s1 -. "db.execute(...)" .-> s11
    s1 -. "select(…).outerjoin(…).order_by(…).limit(limit)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/http_authority.md"
    click s5 "../modules/http_authority.md"
    click s6 "../modules/app_authority.md"
    click s7 "../modules/app_authority.md"
    click s8 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_principals` | `db: Database`, `limit: int` | - | - | `...` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `local_integrity_refusal` | `authority` | `CSRF_MISSING` | - | `request_integrity_refusal(...)` |
| `request_integrity_refusal` | `reason`, `origin`, `own_origin` | `ORIGIN_NOT_ALLOWED`, `ECHOED_ORIGIN_LIMIT`, `ORIGIN_NOT_ALLOWED`, `CSRF_MISSING` | - | `AuthorityError(...)`, `AuthorityError(...)` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `(…).all` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).outerjoin(…).order_by(…).limit` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_principals | require_workspace_admin_authority | 421 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | local_integrity_refusal | 128 | `local_integrity_refusal(authority)` |
| local_integrity_refusal | request_integrity_refusal | 280 | `request_integrity_refusal(reason, origin, own_origin=True)` |
| request_integrity_refusal | AuthorityError | 267 | `AuthorityError('request_integrity_required', ..., extra={...})` |
| request_integrity_refusal | AuthorityError | 272 | `AuthorityError('request_integrity_required', "This change did not carry your session's request token. Reload your session before submitting it.", extra={...})` |
| require_workspace_admin_authority | AuthorityError | 129 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| list_principals | db.info.get | 421 | `db.info.get('authority')` |
| list_principals | (…).all | 422 | `(await db.execute(select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit))).all(data not statically known)` |
| list_principals | db.execute | 422 | `db.execute(...)` |
| list_principals | select(…).outerjoin(…).order_by(…).limit | 423 | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_principals` | `db.info.get` | 421 |
| unresolved_call | `list_principals` | `(await db.execute(select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit))).all` | 422 |
| unresolved_call | `list_principals` | `db.execute` | 422 |
| unresolved_call | `list_principals` | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit` | 423 |
| step_limit | `list_principals` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_principals` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
