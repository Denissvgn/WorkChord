# import_tasks

**Entry point:** `import_tasks` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [iteration_service](../modules/iteration_service.md), [schemas_task](../modules/schemas_task.md), [tasks](../modules/tasks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as import_tasks
    participant p1 as IterationService
    participant p2 as IterationService.get_by_id
    participant p3 as HTTPException
    participant p4 as service.import_tasks
    participant p5 as TasksImportResponse
    participant p6 as len
    participant p7 as service.task_to_response
    participant p8 as TaskImportTriageItemResponse.model_validate
    participant p9 as str
    participant p10 as self.db.execute
    participant p11 as select(…).options(…).where(…).execution_options
    participant p12 as select(…).options(…).where
    participant p13 as select(…).options
    participant p14 as select
    participant p15 as selectinload
    participant p16 as result.scalar_one_or_none
    p0->>p1: IterationService
    p0->>p2: IterationService.get_by_id
    p0-->>p3: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p4: service.import_tasks(iteration_id, data.text, data.destination, expected_revision=data.expected_revision)
    p0->>p5: TasksImportResponse
    p0-->>p6: len(tasks)
    p0-->>p6: len(triage_items)
    p0-->>p6: len(tasks)
    p0-->>p6: len(triage_items)
    p0-->>p7: service.task_to_response(t, iteration.end_date)
    p0-->>p8: TaskImportTriageItemResponse.model_validate(item)
    p0-->>p3: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p9: str(e)
    p2-->>p10: self.db.execute(...)
    p2-->>p11: select(…).options(…).where(…).execution_options(populate_existing=refresh)
    p2-->>p12: select(…).options(…).where(...)
    p2-->>p13: select(…).options(selectinload(...), selectinload(...))
    p2-->>p14: select(Iteration)
    p2-->>p15: selectinload(Iteration.calendar)
    p2-->>p15: selectinload(Iteration.project)
    p2-->>p16: result.scalar_one_or_none
```

> Call sequence diagram shows 21 of 21 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 10 of 10 (0 omitted); unresolved 8 of 8 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 3, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 12, emitted: 12, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `import_tasks` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. import_tasks"]
    s2["2. IterationService"]
    s3["3. IterationService.get_by_id"]
    s4["4. self.db.execute"]
    s5["5. select(…).options(…).where(…).execution_options"]
    s6["6. select(…).options(…).where"]
    s7["7. select(…).options"]
    s8["8. select"]
    s9["9. selectinload"]
    s10["10. selectinload"]
    s11["11. result.scalar_one_or_none"]
    s12["12. HTTPException"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"IterationService.get_by_id(iteration_id)"| s3
    s3 -. "self.db.execute(...)" .-> s4
    s3 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s5
    s3 -. "select(…).options(…).where(...)" .-> s6
    s3 -. "select(…).options(selectinload(...), selectinload(...))" .-> s7
    s3 -. "select(Iteration)" .-> s8
    s3 -. "selectinload(Iteration.calendar)" .-> s9
    s3 -. "selectinload(Iteration.project)" .-> s10
    s3 -. "result.scalar_one_or_none(data not statically known)" .-> s11
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s12
    click s1 "../modules/tasks.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `import_tasks` | `iteration_id: int`, `data: TasksImportRequest`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `status` | - | `TasksImportResponse(...)` |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| import_tasks | IterationService | 803 | `IterationService(db)` |
| import_tasks | IterationService.get_by_id | 804 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 360 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select | 360 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 362 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 363 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 368 | `result.scalar_one_or_none(data not statically known)` |
| import_tasks | HTTPException | 807 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 359 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 360 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 360 |
| external_call | `IterationService.get_by_id` | `select` | 360 |
| external_call | `IterationService.get_by_id` | `selectinload` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 363 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 368 |
| external_call | `import_tasks` | `HTTPException` | 807 |
| step_limit | `import_tasks` | `first 12 steps` | 0 |

## Behavior

This flow starts at `import_tasks` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
