# task_postponement

**Entry point:** `task_postponement` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md), [task_postponement_service](../modules/task_postponement_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_postponement
    participant p1 as TaskPostponementService.get
    participant p2 as domain_result
    participant p3 as TaskPostponementService
    participant p4 as require_project
    participant p5 as latest_postponement
    participant p6 as TaskPostponementService.projection
    participant p7 as get_settings
    participant p8 as postponement_record
    participant p9 as open_postponement
    participant p10 as AuthorityError
    participant p11 as Settings
    participant p12 as _requirement_response
    participant p13 as HTTPException
    participant p14 as self.db.scalar
    participant p15 as exc.detail
    participant p16 as select(…).where (backend/app/services/task…askPostponementService.get)
    participant p17 as select (backend/app/services/task…askPostponementService.get)
    participant p18 as LookupError
    participant p19 as str
    p0->>p1: TaskPostponementService.get
    p0->>p2: domain_result
    p0->>p3: TaskPostponementService
    p1->>p4: require_project
    p1->>p5: latest_postponement
    p1->>p6: TaskPostponementService.projection
    p4->>p7: get_settings
    p6->>p8: postponement_record
    p5->>p9: open_postponement
    p4->>p10: AuthorityError
    p7->>p11: Settings
    p8->>p12: _requirement_response
    p2-->>p13: HTTPException(409, detail=exc.detail(...))
    p1-->>p14: self.db.scalar(...)
    p2-->>p15: exc.detail
    p1-->>p16: select(…).where (backend/app/services/task…askPostponementService.get)(...)
    p2-->>p13: HTTPException(409, detail=exc.detail(...))
    p1-->>p17: select (backend/app/services/task…askPostponementService.get)(Task)
    p2-->>p15: exc.detail
    p1-->>p18: LookupError('Task not found or inaccessible')
    p2-->>p13: HTTPException(422, detail=exc.detail(...))
    p2-->>p15: exc.detail
    p2-->>p13: HTTPException(422, detail=[...])
    p1-->>p18: LookupError('This task has never been postponed')
    p2-->>p19: str(exc)
    p2-->>p13: HTTPException(404, detail=str(...))
    p2-->>p19: str(exc)
    p2-->>p13: HTTPException(422, detail=[...])
    p2-->>p19: str(exc)
    p2-->>p13: HTTPException(404, detail='Task not found or inaccessible')
```

> Call sequence diagram shows 30 of 56 interactions; 26 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 13 of 17 (4 omitted); unresolved 5 of 26 (21 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 21 | - | unresolved | 2 |
| `backend/app/authority.py:require_project` | 21 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/task_postponement_service.py:open_postponement` | 29 | - | unresolved | 4 |
| `backend/app/services/task_postponement_service.py:open_postponement` | 29 | - | external | 1 |
| `backend/app/services/task_postponement_service.py:latest_postponement` | 28 | - | unresolved | 6 |
| `backend/app/services/task_postponement_service.py:latest_postponement` | 28 | - | external | 1 |
| `backend/app/services/task_postponement_service.py:TaskPostponementService.projection` | 43 | - | unresolved | 3 |
| `backend/app/services/task_postponement_service.py:postponement_record` | 47 | - | unresolved | 6 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 10, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 38, emitted: 38, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_postponement` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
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
    s1["1. task_postponement"]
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
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_postponement` | `task_id: int`, `db: DB` | - | - | `...` |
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
| task_postponement | domain_result | 509 | `domain_result(...)` |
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
| step_limit | `task_postponement` | `first 12 steps` | 0 |

## Behavior

Read-only. Returns the task with its open postponement, or its most recent one when it has been reactivated, including each reactivation requirement and whether it is met. A task that was never postponed has none and is reported as not found.
