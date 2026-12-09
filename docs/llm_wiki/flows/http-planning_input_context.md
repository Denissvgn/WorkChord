# planning_input_context

**Entry point:** `planning_input_context` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [commands](../modules/commands.md), [planning_input_context](../modules/planning_input_context.md), [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as planning_input_context
    participant p1 as observe_planning_input
    participant p2 as domain_result
    participant p3 as PlanningInputUnavailable
    participant p4 as PlanningConflict
    participant p5 as HTTPException (backend/app/routers/task_….py:planning_input_context)
    participant p6 as revisions
    participant p7 as HTTPException (backend/app/routers/task_domain.py:domain_result)
    participant p8 as exc.detail
    participant p9 as list
    participant p10 as (…).mappings().first
    participant p11 as (…).mappings (backend/app/services/plan…:observe_planning_input, 3)
    participant p12 as db.execute
    participant p13 as select(…).where (backend/app/services/plan…:observe_planning_input, 3)
    participant p14 as select
    participant p15 as str
    participant p16 as dict
    participant p17 as (…).all
    participant p18 as db.scalars
    participant p19 as select(…).where(…).order_by (backend/app/services/plan…:observe_planning_input, 3)
    p0->>p1: observe_planning_input
    p0->>p2: domain_result
    p1->>p3: PlanningInputUnavailable
    p1->>p4: PlanningConflict
    p0-->>p5: HTTPException (backend/app/routers/task_….py:planning_input_context)(…)
    p1-->>p6: revisions
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))
    p2-->>p8: exc.detail
    p1-->>p9: list(model.__table__.columns)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))
    p1-->>p10: (…).mappings().first
    p2-->>p8: exc.detail
    p1-->>p11: (…).mappings (backend/app/services/plan…:observe_planning_input, 3)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=exc.detail(...))
    p1-->>p12: db.execute(...)
    p2-->>p8: exc.detail
    p1-->>p13: select(…).where (backend/app/services/plan…:observe_planning_input, 3)(...)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=[...])
    p1-->>p14: select(...)
    p2-->>p15: str(exc)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(404, detail=str(...))
    p1-->>p16: dict(row)
    p2-->>p15: str(exc)
    p1-->>p9: list(...)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=[...])
    p1-->>p17: (…).all
    p2-->>p15: str(exc)
    p1-->>p18: db.scalars(...)
    p2-->>p7: HTTPException (backend/app/routers/task_domain.py:domain_result)(404, detail='Task not found or inaccessible')
    p1-->>p19: select(…).where(…).order_by (backend/app/services/plan…:observe_planning_input, 3)(annual.calendar_id)
```

> Call sequence diagram shows 30 of 68 interactions; 38 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 15 of 27 (12 omitted); unresolved 11 of 33 (22 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/planning_input_context.py:observe_planning_input` | 17 | - | unresolved | 22 |
| `backend/app/services/planning_input_context.py:observe_planning_input` | 17 | - | external | 12 |
| `backend/app/services/planning_input_context.py:observe_planning_input` | 17 | [backend/app/commands.py](../modules/commands.md) | internal | 4 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 3, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 22, emitted: 22, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `planning_input_context` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `HTTPException (backend/app/routers/task_….py:planning_input_context)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. planning_input_context"]
    s2["2. HTTPException (backend/app/routers/task_….py:planning_input_context)"]
    s3["3. domain_result"]
    s4["4. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s5["5. exc.detail"]
    s6["6. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. exc.detail"]
    s8["8. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. exc.detail"]
    s10["10. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. str"]
    s12["12. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s1 -. "HTTPException (backend/app/routers/task_….py:planning_input_context)(…)" .-> s2
    s1 -->|"domain_result(observe_planning_input(...))"| s3
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s6
    s3 -. "exc.detail(data not statically known)" .-> s7
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=exc.detail(...))" .-> s8
    s3 -. "exc.detail(data not statically known)" .-> s9
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=[...])" .-> s10
    s3 -. "str(exc)" .-> s11
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(404, detail=str(...))" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s3 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `planning_input_context` | `kind: Literal['calendar', 'project', 'iteration', 'profile', 'member', 'vacation']`, `resource_id: int`, `db: DB`, `creating_member: bool` | - | - | `...` |
| `HTTPException (backend/app/routers/task_….py:planning_input_context)` | - | - | - | - |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| planning_input_context | HTTPException (backend/app/routers/task_….py:planning_input_context) | 39 | `HTTPException(422, detail='Use a positive planning resource identity and a supported member-create context.')` |
| planning_input_context | domain_result | 41 | `domain_result(observe_planning_input(...))` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str | 79 | `str(exc)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 81 | `HTTPException(404, detail=str(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `planning_input_context` | `HTTPException` | 39 |
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `planning_input_context` | `first 12 steps` | 0 |

## Behavior

This flow starts at `planning_input_context` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
