# task_progress_history

**Entry point:** `task_progress_history` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_progress_history
    participant p1 as brief_history_page
    participant p2 as db.get
    participant p3 as HTTPException
    participant p4 as require_project
    participant p5 as list
    participant p6 as (…).all (backend/app/routers/task_…n.py:brief_history_page, 1)
    participant p7 as db.scalars
    participant p8 as select(…).where(…).order_by(…).limit
    participant p9 as select(…).where(…).order_by
    participant p10 as select(…).where (backend/app/routers/task_…n.py:brief_history_page, 1)
    participant p11 as select
    participant p12 as getattr
    participant p13 as (…).all (backend/app/routers/task_…main.py:brief_history_page)
    participant p14 as select(…).where (backend/app/routers/task_…main.py:brief_history_page)
    participant p15 as TaskBriefRevision.revision.in_
    participant p16 as item[…].get
    participant p17 as revisions.get(…).get
    participant p18 as revisions.get
    participant p19 as all
    participant p20 as len
    participant p21 as db.info.get
    participant p22 as get_settings
    participant p23 as AuthorityError
    participant p24 as authority.allows_project_role
    participant p25 as authority.pm_ownership.require
    participant p26 as Settings
    p0->>p1: brief_history_page
    p1-->>p2: db.get(Task, task_id)
    p1-->>p3: HTTPException(404, detail='Task not found or inaccessible')
    p1->>p4: require_project
    p1-->>p5: list(...)
    p1-->>p6: (…).all (backend/app/routers/task_…n.py:brief_history_page, 1)
    p1-->>p7: db.scalars(...)
    p1-->>p8: select(…).where(…).order_by(…).limit(...)
    p1-->>p9: select(…).where(…).order_by(model.id)
    p1-->>p10: select(…).where (backend/app/routers/task_…n.py:brief_history_page, 1)(..., ...)
    p1-->>p11: select(model)
    p1-->>p12: getattr(row, column.name)
    p1-->>p13: (…).all (backend/app/routers/task_…main.py:brief_history_page)
    p1-->>p7: db.scalars(...)
    p1-->>p14: select(…).where (backend/app/routers/task_…main.py:brief_history_page)(..., TaskBriefRevision.revision.in_(...))
    p1-->>p11: select(TaskBriefRevision)
    p1-->>p15: TaskBriefRevision.revision.in_(...)
    p1-->>p16: item[…].get('criterion_texts')
    p1-->>p17: revisions.get(…).get('acceptance_criteria', [...])
    p1-->>p18: revisions.get(item[...], {...})
    p1-->>p19: all(...)
    p1-->>p20: len(rows)
    p1-->>p20: len(rows)
    p4-->>p21: db.info.get('authority')
    p4->>p22: get_settings
    p4->>p23: AuthorityError
    p4-->>p24: authority.allows_project_role(project_id, action)
    p4->>p23: AuthorityError
    p4-->>p25: authority.pm_ownership.require(authority.actor_id, project_id)
    p22->>p26: Settings
```

> Call sequence diagram shows 30 of 30 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 8 of 8 (0 omitted); unresolved 16 of 16 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 4, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 20, emitted: 20, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_progress_history` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `brief_history_page` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.allows_project_role` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `authority.pm_ownership.require` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_progress_history"]
    s2["2. brief_history_page"]
    s3["3. db.get"]
    s4["4. HTTPException"]
    s5["5. require_project"]
    s6["6. db.info.get"]
    s7["7. get_settings"]
    s8["8. Settings"]
    s9["9. AuthorityError"]
    s10["10. authority.allows_project_role"]
    s11["11. AuthorityError"]
    s12["12. authority.pm_ownership.require"]
    s1 -->|"brief_history_page(db, task_id, TaskProgressRecord, after_id, limit)"| s2
    s2 -. "db.get(Task, task_id)" .-> s3
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s4
    s2 -->|"require_project(db, task.project_id)"| s5
    s5 -. "db.info.get('authority')" .-> s6
    s5 -->|"get_settings(data not statically known)"| s7
    s7 -->|"Settings(data not statically known)"| s8
    s5 -->|"AuthorityError('authentication_required', 'Sign in to continue.', 401)"| s9
    s5 -. "authority.allows_project_role(project_id, action)" .-> s10
    s5 -->|"AuthorityError(data not statically known)"| s11
    s5 -. "authority.pm_ownership.require(authority.actor_id, project_id)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s5 "../modules/app_authority.md"
    click s7 "../modules/config.md"
    click s8 "../modules/config.md"
    click s9 "../modules/app_authority.md"
    click s11 "../modules/app_authority.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_progress_history` | `task_id: int`, `db: DB`, `limit: int`, `after_id: int` | `TaskProgressRecord` | - | `...` |
| `brief_history_page` | `db`, `task_id`, `model`, `after_id`, `limit` | `Task`, `TaskProgressRecord` | `item[...]` | `{...}` |
| `db.get` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.allows_project_role` | - | - | - | - |
| `AuthorityError` | - | - | - | - |
| `authority.pm_ownership.require` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_progress_history | brief_history_page | 398 | `brief_history_page(db, task_id, TaskProgressRecord, after_id, limit)` |
| brief_history_page | db.get | 372 | `db.get(Task, task_id)` |
| brief_history_page | HTTPException | 374 | `HTTPException(404, detail='Task not found or inaccessible')` |
| brief_history_page | require_project | 375 | `require_project(db, task.project_id)` |
| require_project | db.info.get | 134 | `db.info.get('authority')` |
| require_project | get_settings | 136 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| require_project | AuthorityError | 138 | `AuthorityError('authentication_required', 'Sign in to continue.', 401)` |
| require_project | authority.allows_project_role | 139 | `authority.allows_project_role(project_id, action)` |
| require_project | AuthorityError | 140 | `AuthorityError(data not statically known)` |
| require_project | authority.pm_ownership.require | 142 | `authority.pm_ownership.require(authority.actor_id, project_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `brief_history_page` | `db.get` | 372 |
| external_call | `brief_history_page` | `HTTPException` | 374 |
| unresolved_call | `require_project` | `db.info.get` | 134 |
| unresolved_call | `require_project` | `authority.allows_project_role` | 139 |
| unresolved_call | `require_project` | `authority.pm_ownership.require` | 142 |
| step_limit | `task_progress_history` | `first 12 steps` | 0 |

## Behavior

This flow starts at `task_progress_history` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
