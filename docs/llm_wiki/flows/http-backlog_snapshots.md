# backlog_snapshots

**Entry point:** `backlog_snapshots` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [backlog_snapshot_service](../modules/backlog_snapshot_service.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as backlog_snapshots
    participant p1 as BacklogSnapshotService.list
    participant p2 as BacklogSnapshotService
    participant p3 as require_project
    participant p4 as (…).all
    participant p5 as self.db.scalars
    participant p6 as select(…).where(…).order_by(…).limit
    participant p7 as select(…).where(…).order_by
    participant p8 as select(…).where
    participant p9 as select
    participant p10 as ApplicationSnapshot.id.desc
    participant p11 as get_settings
    participant p12 as db.info.get
    participant p13 as AuthorityError
    participant p14 as authority.allows_project_role
    participant p15 as authority.pm_ownership.require
    participant p16 as Settings
    p0->>p1: BacklogSnapshotService.list
    p0->>p2: BacklogSnapshotService
    p1->>p3: require_project
    p1-->>p4: (…).all
    p1-->>p5: self.db.scalars(...)
    p1-->>p6: select(…).where(…).order_by(…).limit(...)
    p1-->>p7: select(…).where(…).order_by(ApplicationSnapshot.id.desc(...))
    p1-->>p8: select(…).where(...)
    p1-->>p9: select(ApplicationSnapshot)
    p1-->>p10: ApplicationSnapshot.id.desc
    p1->>p11: get_settings
    p3-->>p12: db.info.get('authority')
    p3->>p11: get_settings
    p3->>p13: AuthorityError
    p3-->>p14: authority.allows_project_role(project_id, action)
    p3->>p13: AuthorityError
    p3-->>p15: authority.pm_ownership.require(authority.actor_id, project_id)
    p11->>p16: Settings
```

> Call sequence diagram shows 18 of 18 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 9 of 9 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 5, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `backlog_snapshots` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `BacklogSnapshotService.list` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.allows_project_role` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.pm_ownership.require` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).all` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `self.db.scalars` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. backlog_snapshots"]
    s2["2. BacklogSnapshotService.list"]
    s3["3. require_project"]
    s4["4. db.info.get"]
    s5["5. get_settings"]
    s6["6. Settings"]
    s7["7. AuthorityError"]
    s8["8. authority.allows_project_role"]
    s9["9. AuthorityError"]
    s10["10. authority.pm_ownership.require"]
    s11["11. (…).all"]
    s12["12. self.db.scalars"]
    s1 -->|"BacklogSnapshotService.list(project_id)"| s2
    s2 -->|"require_project(self.db, project_id)"| s3
    s3 -. "db.info.get('authority')" .-> s4
    s3 -->|"get_settings(data not statically known)"| s5
    s5 -->|"Settings(data not statically known)"| s6
    s3 -->|"AuthorityError('authentication_required', 'Sign in to continue.', 401)"| s7
    s3 -. "authority.allows_project_role(project_id, action)" .-> s8
    s3 -->|"AuthorityError(data not statically known)"| s9
    s3 -. "authority.pm_ownership.require(authority.actor_id, project_id)" .-> s10
    s2 -. "(…).all(data not statically known)" .-> s11
    s2 -. "self.db.scalars(...)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/backlog_snapshot_service.md"
    click s3 "../modules/app_authority.md"
    click s5 "../modules/config.md"
    click s6 "../modules/config.md"
    click s7 "../modules/app_authority.md"
    click s9 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `backlog_snapshots` | `project_id: int`, `db: DB` | - | - | `...` |
| `BacklogSnapshotService.list` | `project_id` | `self.db` | - | `...` |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.allows_project_role` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.pm_ownership.require` | - | - | - | - |
| `(…).all` | - | - | - | - |
| `self.db.scalars` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| backlog_snapshots | BacklogSnapshotService.list | 404 | `BacklogSnapshotService(db).list(project_id)` |
| BacklogSnapshotService.list | require_project | 55 | `require_project(self.db, project_id)` |
| require_project | db.info.get | 134 | `db.info.get('authority')` |
| require_project | get_settings | 136 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_project | AuthorityError | 138 | `AuthorityError('authentication_required', 'Sign in to continue.', 401)` |
| require_project | authority.allows_project_role | 139 | `authority.allows_project_role(project_id, action)` |
| require_project | AuthorityError | 140 | `AuthorityError(data not statically known)` |
| require_project | authority.pm_ownership.require | 142 | `authority.pm_ownership.require(authority.actor_id, project_id)` |
| BacklogSnapshotService.list | (…).all | 56 | `(await self.db.scalars(select(ApplicationSnapshot).where(ApplicationSnapshot.project_id == project_id).order_by(ApplicationSnapshot.id.desc()).limit(get_settings().snapshot_retention_count))).all(data not statically known)` |
| BacklogSnapshotService.list | self.db.scalars | 56 | `self.db.scalars(...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `require_project` | `db.info.get` | 134 |
| unresolved_call | `require_project` | `authority.allows_project_role` | 139 |
| unresolved_call | `require_project` | `authority.pm_ownership.require` | 142 |
| unresolved_call | `BacklogSnapshotService.list` | `(await self.db.scalars(select(ApplicationSnapshot).where(ApplicationSnapshot.project_id == project_id).order_by(ApplicationSnapshot.id.desc()).limit(get_settings().snapshot_retention_count))).all` | 56 |
| unresolved_call | `BacklogSnapshotService.list` | `self.db.scalars` | 56 |
| step_limit | `backlog_snapshots` | `first 12 steps` | 0 |

## Behavior

This flow starts at `backlog_snapshots` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
