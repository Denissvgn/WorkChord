# get_task_timeline_page

**Entry point:** `get_task_timeline_page` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [routers_task_domain](../modules/routers_task_domain.md), [schemas_agent](../modules/schemas_agent.md), and 3 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_timeline_service](../modules/task_timeline_service.md)
- [tasks](../modules/tasks.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_task_timeline_page
    participant p1 as TaskTimelineService.page
    participant p2 as domain_result
    participant p3 as TaskTimelineService
    participant p4 as TaskTimelinePage
    participant p5 as TaskTimelineService.decode
    participant p6 as TaskTimelineService._attach_person_names
    participant p7 as as_utc
    participant p8 as TaskTimelineService.item
    participant p9 as TaskTimelineService._attach_agent_names
    participant p10 as internal_authority
    participant p11 as HTTPException
    participant p12 as exc.detail
    participant p13 as ValueError (backend/app/services/task…:TaskTimelineService.page)
    participant p14 as self.db.scalar
    participant p15 as select(…).where (backend/app/services/task…skTimelineService.page, 1)
    participant p16 as select (backend/app/services/task…:TaskTimelineService.page)
    participant p17 as LookupError
    participant p18 as select(…).where (backend/app/services/task…skTimelineService.page, 2)
    participant p19 as str
    participant p20 as select(…).where (backend/app/services/task…skTimelineService.page, 3)
    p0->>p1: TaskTimelineService.page
    p0->>p2: domain_result
    p0->>p3: TaskTimelineService
    p0->>p4: TaskTimelinePage
    p1->>p5: TaskTimelineService.decode
    p1->>p6: TaskTimelineService._attach_person_names
    p1->>p7: as_utc
    p1->>p8: TaskTimelineService.item
    p1->>p9: TaskTimelineService._attach_agent_names
    p6->>p10: internal_authority
    p2-->>p11: HTTPException(409, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p1-->>p13: ValueError (backend/app/services/task…:TaskTimelineService.page)('Use a timeline page limit from 1 to 500')
    p1-->>p14: self.db.scalar(...)
    p2-->>p11: HTTPException(409, detail=exc.detail(...))
    p1-->>p15: select(…).where (backend/app/services/task…skTimelineService.page, 1)(...)
    p2-->>p12: exc.detail
    p1-->>p16: select (backend/app/services/task…:TaskTimelineService.page)(Task.id)
    p2-->>p11: HTTPException(422, detail=exc.detail(...))
    p1-->>p17: LookupError('Task not found or inaccessible')
    p2-->>p12: exc.detail
    p2-->>p11: HTTPException(422, detail=[...])
    p1-->>p18: select(…).where (backend/app/services/task…skTimelineService.page, 2)(...)
    p2-->>p19: str(exc)
    p1-->>p16: select (backend/app/services/task…:TaskTimelineService.page)(TaskEvent)
    p2-->>p11: HTTPException(404, detail=str(...))
    p1-->>p20: select(…).where (backend/app/services/task…skTimelineService.page, 3)(...)
    p2-->>p19: str(exc)
    p1-->>p16: select (backend/app/services/task…:TaskTimelineService.page)(TaskStatusLog)
    p2-->>p11: HTTPException(422, detail=[...])
```

> Call sequence diagram shows 30 of 123 interactions; 93 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 13 of 54 (41 omitted); unresolved 7 of 58 (51 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 2 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.decode` | 22 | - | external | 14 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.decode` | 22 | [backend/app/utils/time.py](../modules/time.md) | internal | 1 |
| `backend/app/utils/time.py:as_utc` | 36 | - | unresolved | 2 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.page` | 16 | - | unresolved | 17 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.page` | 16 | - | external | 11 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.item` | 67 | - | external | 7 |
| `backend/app/services/task_timeline_service.py:TaskTimelineService.item` | 67 | - | unresolved | 4 |
> Omission summary shows 8 of 13 groups; 5 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 12; effect analysis evaluated: 10, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 55, emitted: 55, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_task_timeline_page` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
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
    s1["1. get_task_timeline_page"]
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
    click s1 "../modules/tasks.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_task_timeline_page` | `task_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]`, `limit: int`, `cursor: str \| None` | - | - | `TaskTimelinePage(...)` |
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
| get_task_timeline_page | domain_result | 1091 | `domain_result(...)` |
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
| step_limit | `get_task_timeline_page` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_task_timeline_page` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
