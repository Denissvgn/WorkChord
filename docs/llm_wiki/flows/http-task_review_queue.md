# task_review_queue

**Entry point:** `task_review_queue` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [app_maintenance](../modules/app_maintenance.md), [config](../modules/config.md), [identity_service](../modules/identity_service.md), and 7 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [app_maintenance](../modules/app_maintenance.md)
- [config](../modules/config.md)
- [identity_service](../modules/identity_service.md)
- [models_identity](../modules/models_identity.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_detail](../modules/task_detail.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_review_projection](../modules/task_review_projection.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_review_queue
    participant p1 as require_project
    participant p2 as acting_reviewer_contributed
    participant p3 as TaskDetailService.page
    participant p4 as TaskDetailService
    participant p5 as get_settings
    participant p6 as acting_principal_id
    participant p7 as reviewer_contributed
    participant p8 as json_text_field
    participant p9 as local_work_profile
    participant p10 as require_identity_writes
    participant p11 as AuthorityError
    participant p12 as TaskReferencePage
    participant p13 as Settings
    participant p14 as internal_authority
    participant p15 as Principal
    participant p16 as IdentitySubject
    participant p17 as _principal_profile
    participant p18 as _JSONDocument
    participant p19 as MaintenanceModeError
    participant p20 as HTTPException
    participant p21 as db.info.get (backend/app/routers/task_…main.py:task_review_queue)
    participant p22 as service.references().where
    participant p23 as service.references
    participant p24 as Task.canceled_at.is_
    participant p25 as Task.is_summary.is_
    participant p26 as query.where (backend/app/routers/task_…main.py:task_review_queue)
    participant p27 as Task.iteration_id.is_
    p0->>p1: require_project
    p0->>p2: acting_reviewer_contributed
    p0->>p3: TaskDetailService.page
    p0->>p4: TaskDetailService
    p1->>p5: get_settings
    p2->>p6: acting_principal_id
    p2->>p7: reviewer_contributed
    p7->>p8: json_text_field
    p6->>p9: local_work_profile
    p6->>p10: require_identity_writes
    p1->>p11: AuthorityError
    p3->>p12: TaskReferencePage
    p5->>p13: Settings
    p6->>p14: internal_authority
    p6->>p15: Principal
    p6->>p16: IdentitySubject
    p7->>p17: _principal_profile
    p8->>p18: _JSONDocument
    p10->>p19: MaintenanceModeError
    p0-->>p20: HTTPException(422, detail='Select backlog or an iteration, not both')
    p0-->>p21: db.info.get (backend/app/routers/task_…main.py:task_review_queue)('authority')
    p0-->>p22: service.references().where(..., Task.canceled_at.is_(...), Task.is_summary.is_(...))
    p0-->>p23: service.references
    p0-->>p24: Task.canceled_at.is_(None)
    p0-->>p25: Task.is_summary.is_(False)
    p0-->>p26: query.where (backend/app/routers/task_…main.py:task_review_queue)(...)
    p0-->>p26: query.where (backend/app/routers/task_…main.py:task_review_queue)(...)
    p0-->>p26: query.where (backend/app/routers/task_…main.py:task_review_queue)(Task.iteration_id.is_(...))
    p0-->>p27: Task.iteration_id.is_(None)
    p0-->>p26: query.where (backend/app/routers/task_…main.py:task_review_queue)(Task.project_id.in_(...))
```

> Call sequence diagram shows 30 of 151 interactions; 121 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 43 (42 omitted); unresolved 10 of 72 (62 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 9 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 9 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/routers/task_domain.py:task_review_queue` | 1 | - | unresolved | 3 |
| `backend/app/services/task_review_projection.py:acting_reviewer_contributed` | 25 | - | unresolved | 1 |
| `backend/app/services/identity_service.py:acting_principal_id` | 27 | - | unresolved | 10 |
| `backend/app/services/identity_service.py:acting_principal_id` | 27 | - | external | 4 |
| `backend/app/services/identity_service.py:local_work_profile` | 30 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 31 | - | unresolved | 1 |
> Omission summary shows 8 of 20 groups; 12 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 37; effect analysis evaluated: 29, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 29 source steps with known totals: observed: 136, emitted: 136, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_review_queue` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `db.info.get (backend/app/routers/task_…main.py:task_review_queue)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskDetailService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `service.references().where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.references` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Task.canceled_at.is_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `Task.is_summary.is_` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `require_project` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `db.info.get (backend/app/authority.py:require_project)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_review_queue"]
    s2["2. db.info.get (backend/app/routers/task_…main.py:task_review_queue)"]
    s3["3. TaskDetailService"]
    s4["4. service.references().where"]
    s5["5. service.references"]
    s6["6. Task.canceled_at.is_"]
    s7["7. Task.is_summary.is_"]
    s8["8. HTTPException"]
    s9["9. require_project"]
    s10["10. db.info.get (backend/app/authority.py:require_project)"]
    s11["11. get_settings"]
    s12["12. Settings"]
    s1 -. "db.info.get (backend/app/routers/task_…main.py:task_review_queue)('authority')" .-> s2
    s1 -->|"TaskDetailService(db)"| s3
    s1 -. "service.references().where(..., Task.canceled_at.is_(...), Task.is_summary.is_(...))" .-> s4
    s1 -. "service.references(data not statically known)" .-> s5
    s1 -. "Task.canceled_at.is_(None)" .-> s6
    s1 -. "Task.is_summary.is_(False)" .-> s7
    s1 -. "HTTPException(422, detail='Select backlog or an iteration, not both')" .-> s8
    s1 -->|"require_project(db, project_id)"| s9
    s9 -. "db.info.get (backend/app/authority.py:require_project)('authority')" .-> s10
    s9 -->|"get_settings(data not statically known)"| s11
    s11 -->|"Settings(data not statically known)"| s12
    click s1 "../modules/routers_task_domain.md"
    click s3 "../modules/task_detail_service.md"
    click s9 "../modules/app_authority.md"
    click s11 "../modules/config.md"
    click s12 "../modules/config.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_review_queue` | `db: DB`, `limit: int`, `after_id: int`, `project_id: int \| None`, `iteration_id: int \| None`, `backlog_only: bool` | `Task`, `Task`, `Task` | - | `...` |
| `db.info.get (backend/app/routers/task_…main.py:task_review_queue)` | - | - | - | - |
| `TaskDetailService` | `db` | - | `self.db` | - |
| `service.references().where` | - | - | - | - |
| `service.references` | - | - | - | - |
| `Task.canceled_at.is_` | - | - | - | - |
| `Task.is_summary.is_` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `require_project` | `db`, `project_id`, `action` | - | - | `none` |
| `db.info.get (backend/app/authority.py:require_project)` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_review_queue | db.info.get (backend/app/routers/task_…main.py:task_review_queue) | 227 | `db.info.get('authority')` |
| task_review_queue | TaskDetailService | 228 | `TaskDetailService(db)` |
| task_review_queue | service.references().where | 229 | `service.references().where(..., Task.canceled_at.is_(...), Task.is_summary.is_(...))` |
| task_review_queue | service.references | 229 | `service.references(data not statically known)` |
| task_review_queue | Task.canceled_at.is_ | 229 | `Task.canceled_at.is_(None)` |
| task_review_queue | Task.is_summary.is_ | 229 | `Task.is_summary.is_(False)` |
| task_review_queue | HTTPException | 231 | `HTTPException(422, detail='Select backlog or an iteration, not both')` |
| task_review_queue | require_project | 234 | `require_project(db, project_id)` |
| require_project | db.info.get (backend/app/authority.py:require_project) | 147 | `db.info.get('authority')` |
| require_project | get_settings | 149 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `task_review_queue` | `db.info.get` | 227 |
| unresolved_call | `task_review_queue` | `service.references().where` | 229 |
| unresolved_call | `task_review_queue` | `service.references` | 229 |
| unresolved_call | `task_review_queue` | `Task.canceled_at.is_` | 229 |
| unresolved_call | `task_review_queue` | `Task.is_summary.is_` | 229 |
| external_call | `task_review_queue` | `HTTPException` | 231 |
| unresolved_call | `require_project` | `db.info.get` | 147 |
| step_limit | `task_review_queue` | `first 12 steps` | 0 |

## Behavior

Returns a bounded independent-review queue under current project review permissions. Scope filters apply before pagination. The executing principal and current progress author are excluded; an unlinked human profile does not substitute for a missing principal or review permission.
