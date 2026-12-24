# get_task_subscription

**Entry point:** `get_task_subscription` (`http`)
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
    participant p0 as get_task_subscription
    participant p1 as DiscussionService.subscription
    participant p2 as domain_result
    participant p3 as DiscussionService
    participant p4 as DiscussionService.principal_id
    participant p5 as DiscussionService.task
    participant p6 as require_project
    participant p7 as get_settings
    participant p8 as AuthorityError
    participant p9 as NotFoundError
    participant p10 as internal_authority
    participant p11 as Settings
    participant p12 as HTTPException
    participant p13 as exc.detail
    participant p14 as self.db.get
    participant p15 as sorted
    participant p16 as str
    participant p17 as self.db.info.get (backend/app/services/disc…ussionService.principal_id)
    participant p18 as self.db.scalar
    participant p19 as select(…).where(…).execution_options
    participant p20 as select(…).where
    p0->>p1: DiscussionService.subscription
    p0->>p2: domain_result
    p0->>p3: DiscussionService
    p1->>p4: DiscussionService.principal_id
    p1->>p5: DiscussionService.task
    p5->>p6: require_project
    p6->>p7: get_settings
    p4->>p8: AuthorityError
    p5->>p9: NotFoundError
    p5->>p10: internal_authority
    p7->>p11: Settings
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p2-->>p13: exc.detail
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p1-->>p14: self.db.get(TaskSubscription, (...))
    p2-->>p13: exc.detail
    p1-->>p15: sorted(EVENTS)
    p2-->>p12: HTTPException(422, detail=exc.detail(...))
    p2-->>p13: exc.detail
    p2-->>p12: HTTPException(422, detail=[...])
    p2-->>p16: str(exc)
    p2-->>p12: HTTPException(404, detail=str(...))
    p2-->>p16: str(exc)
    p2-->>p12: HTTPException(422, detail=[...])
    p2-->>p16: str(exc)
    p2-->>p12: HTTPException(404, detail='Task not found or inaccessible')
    p4-->>p17: self.db.info.get (backend/app/services/disc…ussionService.principal_id)('authority')
    p5-->>p18: self.db.scalar(...)
    p5-->>p19: select(…).where(…).execution_options(populate_existing=True)
    p5-->>p20: select(…).where(...)
```

> Call sequence diagram shows 30 of 47 interactions; 17 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 14 (3 omitted); unresolved 8 of 18 (10 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 20 | - | external | 3 |
| `backend/app/authority.py:require_project` | 26 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 26 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 20 | - | unresolved | 6 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 20 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 38 | - | unresolved | 1 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 20 | [backend/app/services/discussion_service.py](../modules/discussion_service.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 10, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 38, emitted: 38, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_task_subscription` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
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
    s1["1. get_task_subscription"]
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
| `get_task_subscription` | `task_id: int`, `db: DiscussionDatabase` | - | - | `...` |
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
| get_task_subscription | domain_result | 65 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 83 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 75 |
| unresolved_call | `domain_result` | `exc.detail` | 75 |
| external_call | `domain_result` | `HTTPException` | 78 |
| unresolved_call | `domain_result` | `exc.detail` | 78 |
| external_call | `domain_result` | `HTTPException` | 81 |
| external_call | `domain_result` | `HTTPException` | 83 |
| step_limit | `get_task_subscription` | `first 12 steps` | 0 |

## Behavior

Returns only the current human’s task subscription, with version zero for an absent preference row. Other subscribers are not exposed.
