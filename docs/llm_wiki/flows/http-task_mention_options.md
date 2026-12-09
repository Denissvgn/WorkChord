# task_mention_options

**Entry point:** `task_mention_options` (`http`)
**Source:** [routers_discussion](../modules/routers_discussion.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [discussion_service](../modules/discussion_service.md), [not_found](../modules/not_found.md), and 3 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [discussion_service](../modules/discussion_service.md)
- [not_found](../modules/not_found.md)
- [routers_discussion](../modules/routers_discussion.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [sql_semantics](../modules/sql_semantics.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_mention_options
    participant p1 as DiscussionService.mention_options
    participant p2 as domain_result
    participant p3 as DiscussionService
    participant p4 as DiscussionService.task
    participant p5 as portable_contains
    participant p6 as require_project
    participant p7 as get_settings
    participant p8 as internal_authority
    participant p9 as normalize_text
    participant p10 as NotFoundError
    participant p11 as _escaped_like
    participant p12 as AuthorityError
    participant p13 as Settings
    participant p14 as HTTPException
    participant p15 as exc.detail
    participant p16 as len
    participant p17 as ValueError
    participant p18 as select(…).where (backend/app/services/disc…Service.mention_options, 1)
    participant p19 as select (backend/app/services/disc…ionService.mention_options)
    participant p20 as select(…).where (backend/app/services/disc…Service.mention_options, 2)
    participant p21 as str
    participant p22 as WorkspaceMembership.role.in_
    p0->>p1: DiscussionService.mention_options
    p0->>p2: domain_result
    p0->>p3: DiscussionService
    p1->>p4: DiscussionService.task
    p1->>p5: portable_contains
    p4->>p6: require_project
    p6->>p7: get_settings
    p1->>p8: internal_authority
    p5->>p9: normalize_text
    p4->>p10: NotFoundError
    p5->>p11: _escaped_like
    p4->>p12: AuthorityError
    p7->>p13: Settings
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p2-->>p15: exc.detail
    p1-->>p16: len(query)
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p1-->>p17: ValueError('Use a bounded mention query')
    p2-->>p15: exc.detail
    p2-->>p14: HTTPException(422, detail=exc.detail(...))
    p1-->>p18: select(…).where (backend/app/services/disc…Service.mention_options, 1)(...)
    p2-->>p15: exc.detail
    p1-->>p19: select (backend/app/services/disc…ionService.mention_options)(ProjectMembership.principal_id)
    p2-->>p14: HTTPException(422, detail=[...])
    p1-->>p20: select(…).where (backend/app/services/disc…Service.mention_options, 2)(WorkspaceMembership.role.in_(...))
    p2-->>p21: str(exc)
    p1-->>p19: select (backend/app/services/disc…ionService.mention_options)(WorkspaceMembership.principal_id)
    p2-->>p14: HTTPException(404, detail=str(...))
    p1-->>p22: WorkspaceMembership.role.in_([...])
    p2-->>p21: str(exc)
```

> Call sequence diagram shows 30 of 76 interactions; 46 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 23 (12 omitted); unresolved 6 of 35 (29 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 3 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | - | unresolved | 9 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | - | external | 3 |
| `backend/app/authority.py:require_project` | 23 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 23 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/authority.py:internal_authority` | 34 | - | unresolved | 1 |
| `backend/app/services/discussion_service.py:DiscussionService.task` | 17 | [backend/app/services/discussion_service.py](../modules/discussion_service.md) | internal | 1 |
> Omission summary shows 8 of 16 groups; 8 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 19; effect analysis evaluated: 13, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 13 source steps with known totals: observed: 57, emitted: 57, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_mention_options` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
    s1["1. task_mention_options"]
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
| `task_mention_options` | `task_id: int`, `db: DiscussionDatabase`, `q: str`, `after_id: int`, `limit: int` | - | - | `...` |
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
| task_mention_options | domain_result | 44 | `domain_result(...)` |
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
| step_limit | `task_mention_options` | `first 12 steps` | 0 |

## Behavior

This flow starts at `task_mention_options` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
