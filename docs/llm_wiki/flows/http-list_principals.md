# list_principals

**Entry point:** `list_principals` (`http`)
**Source:** [routers_identity](../modules/routers_identity.md)
**Modules touched:** [authority](../modules/authority.md), [http_authority](../modules/http_authority.md), [routers_identity](../modules/routers_identity.md)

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
    participant p10 as AuthorityError
    p0->>p1: require_workspace_admin_authority
    p0-->>p2: db.info.get('authority')
    p0-->>p3: (…).all
    p0-->>p4: db.execute(...)
    p0-->>p5: select(…).outerjoin(…).order_by(…).limit(limit)
    p0-->>p6: select(…).outerjoin(…).order_by(Principal.id)
    p0-->>p7: select(…).outerjoin(WorkspaceMembership, ...)
    p0-->>p8: select(Principal, WorkspaceMembership)
    p1->>p9: is_workspace_admin
    p1->>p10: AuthorityError
    p1->>p10: AuthorityError
```

> Call sequence diagram shows 11 of 11 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 3, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_principals` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `require_workspace_admin_authority` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `is_workspace_admin` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).order_by(…).limit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin(…).order_by` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).outerjoin` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_principals"]
    s2["2. require_workspace_admin_authority"]
    s3["3. is_workspace_admin"]
    s4["4. AuthorityError"]
    s5["5. AuthorityError"]
    s6["6. db.info.get"]
    s7["7. (…).all"]
    s8["8. db.execute"]
    s9["9. select(…).outerjoin(…).order_by(…).limit"]
    s10["10. select(…).outerjoin(…).order_by"]
    s11["11. select(…).outerjoin"]
    s12["12. select"]
    s1 -->|"require_workspace_admin_authority(db.info.get(...), write=False)"| s2
    s2 -->|"is_workspace_admin(authority, write=write)"| s3
    s2 -->|"AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')"| s4
    s2 -->|"AuthorityError('operator_required', 'Workspace operator permission is required.')"| s5
    s1 -. "db.info.get('authority')" .-> s6
    s1 -. "(…).all(data not statically known)" .-> s7
    s1 -. "db.execute(...)" .-> s8
    s1 -. "select(…).outerjoin(…).order_by(…).limit(limit)" .-> s9
    s1 -. "select(…).outerjoin(…).order_by(Principal.id)" .-> s10
    s1 -. "select(…).outerjoin(WorkspaceMembership, ...)" .-> s11
    s1 -. "select(Principal, WorkspaceMembership)" .-> s12
    click s1 "../modules/routers_identity.md"
    click s2 "../modules/http_authority.md"
    click s3 "../modules/http_authority.md"
    click s4 "../modules/authority.md"
    click s5 "../modules/authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_principals` | `db: Database`, `limit: int` | - | - | `...` |
| `require_workspace_admin_authority` | `authority`, `write` | - | - | `authority` |
| `is_workspace_admin` | `authority`, `write` | - | - | `False`, `True`, `False`, `...` |
| `AuthorityError` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `db.info.get` | - | - | - | - |
| `(…).all` | - | - | - | - |
| `db.execute` | - | - | - | - |
| `select(…).outerjoin(…).order_by(…).limit` | - | - | - | - |
| `select(…).outerjoin(…).order_by` | - | - | - | - |
| `select(…).outerjoin` | - | - | - | - |
| `select` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_principals | require_workspace_admin_authority | 411 | `require_workspace_admin_authority(db.info.get(...), write=False)` |
| require_workspace_admin_authority | is_workspace_admin | 124 | `is_workspace_admin(authority, write=write)` |
| require_workspace_admin_authority | AuthorityError | 127 | `AuthorityError('request_integrity_required', 'Reload your session before submitting this change.')` |
| require_workspace_admin_authority | AuthorityError | 128 | `AuthorityError('operator_required', 'Workspace operator permission is required.')` |
| list_principals | db.info.get | 411 | `db.info.get('authority')` |
| list_principals | (…).all | 412 | `(await db.execute(select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit))).all(data not statically known)` |
| list_principals | db.execute | 412 | `db.execute(...)` |
| list_principals | select(…).outerjoin(…).order_by(…).limit | 413 | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit)` |
| list_principals | select(…).outerjoin(…).order_by | 413 | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id)` |
| list_principals | select(…).outerjoin | 413 | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, ...)` |
| list_principals | select | 413 | `select(Principal, WorkspaceMembership)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_principals` | `db.info.get` | 411 |
| unresolved_call | `list_principals` | `(await db.execute(select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit(limit))).all` | 412 |
| unresolved_call | `list_principals` | `db.execute` | 412 |
| unresolved_call | `list_principals` | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by(Principal.id).limit` | 413 |
| unresolved_call | `list_principals` | `select(Principal, WorkspaceMembership).outerjoin(WorkspaceMembership, WorkspaceMembership.principal_id == Principal.id).order_by` | 413 |
| unresolved_call | `list_principals` | `select(Principal, WorkspaceMembership).outerjoin` | 413 |
| external_call | `list_principals` | `select` | 413 |

## Behavior

This flow starts at `list_principals` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
