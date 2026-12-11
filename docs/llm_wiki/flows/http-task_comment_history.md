# task_comment_history

**Entry point:** `task_comment_history` (`http`)
**Source:** [routers_discussion](../modules/routers_discussion.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [discussion_service](../modules/discussion_service.md), [not_found](../modules/not_found.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [discussion_service](../modules/discussion_service.md)
- [not_found](../modules/not_found.md)
- [routers_discussion](../modules/routers_discussion.md)
- [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_comment_history
    participant p1 as DiscussionService.history
    participant p2 as domain_result
    participant p3 as DiscussionService
    participant p4 as DiscussionService.task
    participant p5 as require_project
    participant p6 as get_settings
    participant p7 as NotFoundError
    participant p8 as AuthorityError
    participant p9 as internal_authority
    participant p10 as Settings
    participant p11 as HTTPException
    participant p12 as exc.detail
    participant p13 as self.db.scalar (backend/app/services/disc…:DiscussionService.history)
    participant p14 as select(…).where (backend/app/services/disc…:DiscussionService.history)
    participant p15 as select (backend/app/services/disc…:DiscussionService.history)
    participant p16 as ValueError
    participant p17 as (…).all
    participant p18 as str
    participant p19 as self.db.scalars
    participant p20 as select(…).where(…).order_by(…).limit
    participant p21 as select(…).where(…).order_by
    participant p22 as select(…).where (backend/app/services/disc…scussionService.history, 1)
    p0->>p1: DiscussionService.history
    p0->>p2: domain_result
    p0->>p3: DiscussionService
    p1->>p4: DiscussionService.task
    p4->>p5: require_project
    p5->>p6: get_settings
    p1->>p7: NotFoundError
    p4->>p8: AuthorityError
    p4->>p9: internal_authority
    p6->>p10: Settings
    p2-->>p11: HTTPException(409, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p1-->>p13: self.db.scalar (backend/app/services/disc…:DiscussionService.history)(...)
    p2-->>p11: HTTPException(409, detail=exc.detail(...))
    p1-->>p14: select(…).where (backend/app/services/disc…:DiscussionService.history)(..., ...)
    p2-->>p12: exc.detail
    p1-->>p15: select (backend/app/services/disc…:DiscussionService.history)(TaskComment)
    p2-->>p11: HTTPException(422, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p1-->>p16: ValueError('Use a bounded history cursor')
    p2-->>p11: HTTPException(422, detail=[...])
    p1-->>p17: (…).all
    p2-->>p18: str(exc)
    p1-->>p19: self.db.scalars(...)
    p2-->>p11: HTTPException(404, detail=str(...))
    p1-->>p20: select(…).where(…).order_by(…).limit(...)
    p2-->>p18: str(exc)
    p1-->>p21: select(…).where(…).order_by(TaskCommentRevision.version)
    p2-->>p11: HTTPException(422, detail=[...])
    p1-->>p22: select(…).where (backend/app/services/disc…scussionService.history, 1)(..., ...)
```

> Call sequence diagram shows 30 of 55 interactions; 25 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 18 (8 omitted); unresolved 10 of 23 (13 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 2 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | - | unresolved | 9 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | - | external | 3 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 23 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 23 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/authority.py:internal_authority` | 35 | - | unresolved | 1 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | [backend/app/services/discussion_service.py](../modules/discussion_service.md) | internal | 1 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 15; effect analysis evaluated: 8, partial: 0, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 40, emitted: 40, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_comment_history` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
    s1["1. task_comment_history"]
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
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_discussion.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_comment_history` | `task_id: int`, `comment_id: int`, `db: DiscussionDatabase`, `after_version: int`, `limit: int` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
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
| task_comment_history | domain_result | 60 | `domain_result(...)` |
| domain_result | HTTPException | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str | 79 | `str(exc)` |
| domain_result | HTTPException | 81 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 81 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `task_comment_history` | `first 12 steps` | 0 |

## Behavior

Reads bounded immutable revisions only after authorizing the original task scope and comment identity. Discussion history is separate from progress and review verdicts.
