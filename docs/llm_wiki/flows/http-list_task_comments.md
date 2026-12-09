# list_task_comments

**Entry point:** `list_task_comments` (`http`)
**Source:** [routers_discussion](../modules/routers_discussion.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [discussion_service](../modules/discussion_service.md), [routers_discussion](../modules/routers_discussion.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [discussion_service](../modules/discussion_service.md)
- [routers_discussion](../modules/routers_discussion.md)
- [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_task_comments
    participant p1 as DiscussionService.list
    participant p2 as domain_result
    participant p3 as DiscussionService
    participant p4 as DiscussionService.task
    participant p5 as DiscussionService.author_names
    participant p6 as require_project
    participant p7 as get_settings
    participant p8 as DiscussionService.serialize
    participant p9 as internal_authority
    participant p10 as AuthorityError
    participant p11 as Settings
    participant p12 as HTTPException
    participant p13 as exc.detail
    participant p14 as ValueError (backend/app/services/disc….py:DiscussionService.list)
    participant p15 as (…).all
    participant p16 as self.db.scalars
    participant p17 as select(…).where(…).order_by(…).limit
    participant p18 as select(…).where(…).order_by
    participant p19 as select(…).where (backend/app/services/disc….py:DiscussionService.list)
    participant p20 as str
    participant p21 as select (backend/app/services/disc….py:DiscussionService.list)
    participant p22 as name
    p0->>p1: DiscussionService.list
    p0->>p2: domain_result
    p0->>p3: DiscussionService
    p1->>p4: DiscussionService.task
    p1->>p5: DiscussionService.author_names
    p4->>p6: require_project
    p6->>p7: get_settings
    p1->>p8: DiscussionService.serialize
    p5->>p9: internal_authority
    p4->>p10: AuthorityError
    p7->>p11: Settings
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p2-->>p13: exc.detail
    p1-->>p14: ValueError (backend/app/services/disc….py:DiscussionService.list)('Use a limit from 1 to 100 and a nonnegative cursor')
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p1-->>p15: (…).all
    p2-->>p13: exc.detail
    p1-->>p16: self.db.scalars(...)
    p2-->>p12: HTTPException(422, detail=exc.detail(...))
    p1-->>p17: select(…).where(…).order_by(…).limit(...)
    p2-->>p13: exc.detail
    p1-->>p18: select(…).where(…).order_by(TaskComment.id)
    p2-->>p12: HTTPException(404, detail=str(...))
    p1-->>p19: select(…).where (backend/app/services/disc….py:DiscussionService.list)(..., ...)
    p2-->>p20: str(exc)
    p1-->>p21: select (backend/app/services/disc….py:DiscussionService.list)(TaskComment)
    p2-->>p12: HTTPException(422, detail=[...])
    p2-->>p20: str(exc)
    p2-->>p12: HTTPException(404, detail='Task not found or inaccessible')
    p1-->>p22: name(comment)
```

> Call sequence diagram shows 30 of 68 interactions; 38 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 20 (10 omitted); unresolved 9 of 33 (24 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 15 | - | unresolved | 9 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 15 | - | external | 4 |
| `backend/app/authority.py:require_project` | 21 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 21 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 15 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 32 | - | unresolved | 1 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 15 | [backend/app/services/discussion_service.py](../modules/discussion_service.md) | internal | 1 |
| `backend/app/services/discussion_service.py:DiscussionService.author_names` | 47 | - | external | 4 |
> Omission summary shows 8 of 10 groups; 2 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 11, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 11 source steps with known totals: observed: 45, emitted: 45, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_task_comments` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_task_comments"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. str"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(404, detail=str(...))" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(422, detail=[...])" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_discussion.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_task_comments` | `task_id: int`, `db: DiscussionDatabase`, `after_id: int`, `limit: int` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_task_comments | domain_result | 39 | `domain_result(...)` |
| domain_result | HTTPException | 60 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 60 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 62 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 62 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 65 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 67 | `str(exc)` |
| domain_result | HTTPException | 69 | `HTTPException(422, detail=[...])` |
| domain_result | str | 69 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 60 |
| unresolved_call | `domain_result` | `exc.detail` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `domain_result` | `exc.detail` | 62 |
| external_call | `domain_result` | `HTTPException` | 65 |
| unresolved_call | `domain_result` | `exc.detail` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| external_call | `domain_result` | `HTTPException` | 69 |
| step_limit | `list_task_comments` | `first 12 steps` | 0 |

## Behavior

Returns a bounded cursor page of discussion for an accessible task. Original task identity preserves attribution and history after supported restoration. Missing and inaccessible task scope use the same unavailable boundary.
