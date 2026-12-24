# tasks_needing_model

**Entry point:** `tasks_needing_model` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md), [schemas_task_model_choice](../modules/schemas_task_model_choice.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_task_model_choice](../modules/schemas_task_model_choice.md)
- [services_task_model_choice](../modules/services_task_model_choice.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as tasks_needing_model
    participant p1 as TaskModelChoiceService.pending
    participant p2 as domain_result
    participant p3 as TaskModelChoiceService
    participant p4 as TaskModelChoiceService._authorize
    participant p5 as require_project
    participant p6 as _task_info
    participant p7 as get_settings
    participant p8 as _live
    participant p9 as _routing
    participant p10 as ModelTaskPage
    participant p11 as ModelTask
    participant p12 as AuthorityError
    participant p13 as Settings
    participant p14 as HTTPException
    participant p15 as exc.detail
    participant p16 as select(…).where(…).order_by(…).limit
    participant p17 as select(…).where(…).order_by
    participant p18 as select(…).where (backend/app/services/task…ModelChoiceService.pending)
    participant p19 as select (backend/app/services/task…ModelChoiceService.pending)
    participant p20 as Task.is_summary.is_
    participant p21 as Task.planned_binding_id.is_
    participant p22 as str
    participant p23 as Task.claimed_by.is_
    p0->>p1: TaskModelChoiceService.pending
    p0->>p2: domain_result
    p0->>p3: TaskModelChoiceService
    p1->>p4: TaskModelChoiceService._authorize
    p1->>p5: require_project
    p1->>p6: _task_info
    p5->>p7: get_settings
    p1->>p8: _live
    p1->>p9: _routing
    p1->>p10: ModelTaskPage
    p6->>p11: ModelTask
    p4->>p12: AuthorityError
    p7->>p13: Settings
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p2-->>p15: exc.detail
    p1-->>p16: select(…).where(…).order_by(…).limit(101)
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p1-->>p17: select(…).where(…).order_by(Task.id)
    p2-->>p15: exc.detail
    p1-->>p18: select(…).where (backend/app/services/task…ModelChoiceService.pending)(…)
    p2-->>p14: HTTPException(422, detail=exc.detail(...))
    p1-->>p19: select (backend/app/services/task…ModelChoiceService.pending)(Task)
    p2-->>p15: exc.detail
    p1-->>p20: Task.is_summary.is_(False)
    p2-->>p14: HTTPException(422, detail=[...])
    p1-->>p21: Task.planned_binding_id.is_(None)
    p2-->>p22: str(exc)
    p1-->>p23: Task.claimed_by.is_(None)
    p2-->>p14: HTTPException(404, detail=str(...))
    p2-->>p22: str(exc)
```

> Call sequence diagram shows 30 of 52 interactions; 22 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 8 of 14 (6 omitted); unresolved 9 of 23 (14 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 3 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService._authorize` | 17 | - | unresolved | 1 |
| `backend/app/services/task_model_choice.py:_live` | 27 | - | unresolved | 3 |
| `backend/app/services/task_model_choice.py:_live` | 27 | - | external | 1 |
| `backend/app/authority.py:require_project` | 32 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 32 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService.pending` | 16 | - | unresolved | 6 |
| `backend/app/services/task_model_choice.py:TaskModelChoiceService.pending` | 16 | - | external | 2 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 16; effect analysis evaluated: 10, partial: 0, unavailable: 6. Counts include steps omitted from the displayed trace.

Collector observations for 10 source steps with known totals: observed: 30, emitted: 30, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `tasks_needing_model` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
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
    s1["1. tasks_needing_model"]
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
| `tasks_needing_model` | `db: DB`, `after_id: int`, `project_id: int \| None` | - | - | `...` |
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
| tasks_needing_model | domain_result | 289 | `domain_result(...)` |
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
| step_limit | `tasks_needing_model` | `first 12 steps` | 0 |

## Behavior

This flow starts at `tasks_needing_model` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
