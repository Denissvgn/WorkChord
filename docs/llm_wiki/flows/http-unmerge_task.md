# unmerge_task

**Entry point:** `unmerge_task` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [iteration_service](../modules/iteration_service.md), [tasks](../modules/tasks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as unmerge_task
    participant p1 as service.get_by_id
    participant p2 as HTTPException
    participant p3 as len
    participant p4 as IterationService
    participant p5 as IterationService.get_by_id
    participant p6 as service.unmerge_task
    participant p7 as service.task_to_response
    participant p8 as self.db.execute
    participant p9 as select(…).options(…).where(…).execution_options
    participant p10 as select(…).options(…).where
    participant p11 as select(…).options
    participant p12 as select
    participant p13 as selectinload
    participant p14 as result.scalar_one_or_none
    p0-->>p1: service.get_by_id(task_id)
    p0-->>p2: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p3: len(task.children)
    p0-->>p2: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task has no children to unmerge')
    p0->>p4: IterationService
    p0->>p5: IterationService.get_by_id
    p0-->>p6: service.unmerge_task(task_id, data.delete_parent, expected_revisions=...)
    p0-->>p7: service.task_to_response(t, ...)
    p5-->>p8: self.db.execute(...)
    p5-->>p9: select(…).options(…).where(…).execution_options(populate_existing=refresh)
    p5-->>p10: select(…).options(…).where(...)
    p5-->>p11: select(…).options(selectinload(...), selectinload(...))
    p5-->>p12: select(Iteration)
    p5-->>p13: selectinload(Iteration.calendar)
    p5-->>p13: selectinload(Iteration.project)
    p5-->>p14: result.scalar_one_or_none
```

> Call sequence diagram shows 16 of 16 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 6 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 10, emitted: 10, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `unmerge_task` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.get_by_id` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `len` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. unmerge_task"]
    s2["2. service.get_by_id"]
    s3["3. HTTPException"]
    s4["4. len"]
    s5["5. HTTPException"]
    s6["6. IterationService"]
    s7["7. IterationService.get_by_id"]
    s8["8. self.db.execute"]
    s9["9. select(…).options(…).where(…).execution_options"]
    s10["10. select(…).options(…).where"]
    s11["11. select(…).options"]
    s12["12. select"]
    s1 -. "service.get_by_id(task_id)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s3
    s1 -. "len(task.children)" .-> s4
    s1 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task has no children to unmerge')" .-> s5
    s1 -->|"IterationService(db)"| s6
    s1 -->|"IterationService.get_by_id(task.iteration_id)"| s7
    s7 -. "self.db.execute(...)" .-> s8
    s7 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s9
    s7 -. "select(…).options(…).where(...)" .-> s10
    s7 -. "select(…).options(selectinload(...), selectinload(...))" .-> s11
    s7 -. "select(Iteration)" .-> s12
    click s1 "../modules/tasks.md"
    click s6 "../modules/iteration_service.md"
    click s7 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `unmerge_task` | `task_id: int`, `data: TaskUnmerge`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `status` | - | `...` |
| `service.get_by_id` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `len` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `IterationService` | - | - | - | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| unmerge_task | service.get_by_id | 747 | `service.get_by_id(task_id)` |
| unmerge_task | HTTPException | 749 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| unmerge_task | len | 754 | `len(task.children)` |
| unmerge_task | HTTPException | 755 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Task has no children to unmerge')` |
| unmerge_task | IterationService | 760 | `IterationService(db)` |
| unmerge_task | IterationService.get_by_id | 761 | `iteration_service.get_by_id(task.iteration_id)` |
| IterationService.get_by_id | self.db.execute | 340 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 341 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 341 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 341 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select | 341 | `select(Iteration)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `unmerge_task` | `service.get_by_id` | 747 |
| external_call | `unmerge_task` | `HTTPException` | 749 |
| external_call | `unmerge_task` | `HTTPException` | 755 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 340 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 341 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 341 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 341 |
| external_call | `IterationService.get_by_id` | `select` | 341 |
| step_limit | `unmerge_task` | `first 12 steps` | 0 |

## Behavior

This flow starts at `unmerge_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
