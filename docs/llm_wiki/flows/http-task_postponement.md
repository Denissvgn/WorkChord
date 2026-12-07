# task_postponement

**Entry point:** `task_postponement` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [authority](../modules/authority.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md), [task_postponement_service](../modules/task_postponement_service.md)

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
    participant p20 as db.info.get
    participant p21 as tasks.get_by_id
    participant p22 as db.scalar (backend/app/services/task…ice.py:latest_postponement)
    participant p23 as tasks.task_to_response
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
    p2-->>p13: HTTPException(404, detail=str(...))
    p2-->>p19: str(exc)
    p2-->>p13: HTTPException(422, detail=[...])
    p1-->>p18: LookupError('This task has never been postponed')
    p2-->>p19: str(exc)
    p2-->>p13: HTTPException(404, detail='Task not found or inaccessible')
    p4-->>p20: db.info.get('authority')
    p6-->>p21: tasks.get_by_id(task_id)
    p5-->>p22: db.scalar (backend/app/services/task…ice.py:latest_postponement)(...)
    p6-->>p23: tasks.task_to_response(task)
```

> Call sequence diagram shows 30 of 52 interactions; 22 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 14 (4 omitted); unresolved 8 of 25 (17 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/authority.py:require_project` | 17 | - | unresolved | 1 |
| `backend/app/authority.py:require_project` | 17 | [backend/app/authority.py](../modules/authority.md) | internal | 1 |
| `backend/app/services/task_postponement_service.py:open_postponement` | 25 | - | unresolved | 4 |
| `backend/app/services/task_postponement_service.py:open_postponement` | 25 | - | external | 1 |
| `backend/app/services/task_postponement_service.py:latest_postponement` | 24 | - | unresolved | 5 |
| `backend/app/services/task_postponement_service.py:latest_postponement` | 24 | - | external | 1 |
| `backend/app/services/task_postponement_service.py:TaskPostponementService.projection` | 39 | - | unresolved | 1 |
| `backend/app/services/task_postponement_service.py:postponement_record` | 43 | - | unresolved | 6 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 14; effect analysis evaluated: 10, partial: 0, unavailable: 4. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 36, emitted: 36, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_postponement` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskPostponementService.get` | `available` | `evaluated` | `available` | `5` | `5` | `0` |

```mermaid
flowchart LR
    s1["1. task_postponement"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. TaskPostponementService.get"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(404, detail=str(...))" .-> s7
    s2 -. "str(exc)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s11
    s1 -->|"TaskPostponementService.get(task_id)"| s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s12 "../modules/task_postponement_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_postponement` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `TaskPostponementService.get` | `task_id` | `Task`, `self.db`, `self.db` | - | `...` |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_postponement | domain_result | 448 | `domain_result(...)` |
| domain_result | HTTPException | 59 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 59 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 61 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 61 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 63 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 63 | `str(exc)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=[...])` |
| domain_result | str | 65 | `str(exc)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail='Task not found or inaccessible')` |
| task_postponement | TaskPostponementService.get | 448 | `TaskPostponementService(db).get(task_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 59 |
| unresolved_call | `domain_result` | `exc.detail` | 59 |
| external_call | `domain_result` | `HTTPException` | 61 |
| unresolved_call | `domain_result` | `exc.detail` | 61 |
| external_call | `domain_result` | `HTTPException` | 63 |
| external_call | `domain_result` | `HTTPException` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| step_limit | `task_postponement` | `first 12 steps` | 0 |

## Behavior

Read-only. Returns the task with its open postponement, or its most recent one when it has been reactivated, including each reactivation requirement and whether it is met. A task that was never postponed has none and is reported as not found.
