# create_subtask

**Entry point:** `create_subtask` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), and 4 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [iteration_service](../modules/iteration_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [tasks](../modules/tasks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_subtask
    participant p1 as annotate
    participant p2 as IterationService
    participant p3 as IterationService.get_by_id
    participant p4 as awaiting_merge_approvals
    participant p5 as acceptance_flags
    participant p6 as _current
    participant p7 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p8 as stale_reasons
    participant p9 as task_context
    participant p10 as current_submission
    participant p11 as _latest_start_records
    participant p12 as _latest_approvals
    participant p13 as start_eligible (backend/app/services/merge_approval_service.py)
    participant p14 as pull_request_key
    participant p15 as digest
    participant p16 as _sha
    participant p17 as HTTPException
    participant p18 as service.create_subtask
    participant p19 as str
    participant p20 as service.task_to_response
    participant p21 as self.db.execute
    participant p22 as set (backend/app/services/acce…prerequisites.py:annotate)
    participant p23 as select(…).options(…).where(…).execution_options
    participant p24 as list
    participant p25 as select(…).options(…).where
    participant p26 as pending.pop
    participant p27 as select(…).options
    participant p28 as id
    participant p29 as select (backend/app/services/iter…terationService.get_by_id)
    p0->>p1: annotate
    p0->>p2: IterationService
    p0->>p3: IterationService.get_by_id
    p1->>p4: awaiting_merge_approvals
    p1->>p5: acceptance_flags
    p4->>p6: _current
    p4->>p7: start_eligible (backend/app/services/accepted_prerequisites.py)
    p6->>p8: stale_reasons
    p8->>p9: task_context
    p8->>p10: current_submission
    p1->>p11: _latest_start_records
    p4->>p12: _latest_approvals
    p7->>p13: start_eligible (backend/app/services/merge_approval_service.py)
    p8->>p14: pull_request_key
    p9->>p15: digest
    p10->>p16: _sha
    p0-->>p17: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p18: service.create_subtask(task_id, data)
    p0-->>p19: str(e)
    p0-->>p17: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p20: service.task_to_response(task, ...)
    p3-->>p21: self.db.execute(...)
    p1-->>p22: set (backend/app/services/acce…prerequisites.py:annotate)
    p3-->>p23: select(…).options(…).where(…).execution_options(populate_existing=refresh)
    p1-->>p24: list(responses)
    p3-->>p25: select(…).options(…).where(...)
    p1-->>p26: pending.pop
    p3-->>p27: select(…).options(selectinload(...), selectinload(...))
    p1-->>p28: id(node)
    p3-->>p29: select (backend/app/services/iter…terationService.get_by_id)(Iteration)
```

> Call sequence diagram shows 30 of 111 interactions; 81 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 7 of 31 (24 omitted); unresolved 7 of 60 (53 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 7 | - | external | 2 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 7 | - | unresolved | 1 |
| `backend/app/services/accepted_prerequisites.py:annotate` | 17 | - | unresolved | 13 |
| `backend/app/services/accepted_prerequisites.py:annotate` | 17 | - | external | 6 |
| `backend/app/services/accepted_prerequisites.py:_latest_start_records` | 32 | - | unresolved | 7 |
| `backend/app/services/accepted_prerequisites.py:_latest_start_records` | 32 | - | external | 4 |
| `backend/app/services/accepted_prerequisites.py:_latest_approvals` | 51 | - | external | 5 |
| `backend/app/services/accepted_prerequisites.py:_latest_approvals` | 51 | - | unresolved | 7 |
> Omission summary shows 8 of 18 groups; 10 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 21; effect analysis evaluated: 20, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 20 source steps with known totals: observed: 92, emitted: 92, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_subtask` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.create_subtask` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_subtask"]
    s2["2. service.create_subtask"]
    s3["3. HTTPException"]
    s4["4. str"]
    s5["5. HTTPException"]
    s6["6. IterationService"]
    s7["7. IterationService.get_by_id"]
    s8["8. self.db.execute"]
    s9["9. select(…).options(…).where(…).execution_options"]
    s10["10. select(…).options(…).where"]
    s11["11. select(…).options"]
    s12["12. select (backend/app/services/iter…terationService.get_by_id)"]
    s1 -. "service.create_subtask(task_id, data)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))" .-> s3
    s1 -. "str(e)" .-> s4
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s5
    s1 -->|"IterationService(db)"| s6
    s1 -->|"IterationService.get_by_id(task.iteration_id)"| s7
    s7 -. "self.db.execute(...)" .-> s8
    s7 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s9
    s7 -. "select(…).options(…).where(...)" .-> s10
    s7 -. "select(…).options(selectinload(...), selectinload(...))" .-> s11
    s7 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s12
    click s1 "../modules/tasks.md"
    click s6 "../modules/iteration_service.md"
    click s7 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_subtask` | `task_id: int`, `data: TaskCreate`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `status` | - | `response` |
| `service.create_subtask` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `IterationService` | - | - | - | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_subtask | service.create_subtask | 594 | `service.create_subtask(task_id, data)` |
| create_subtask | HTTPException | 596 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))` |
| create_subtask | str | 598 | `str(e)` |
| create_subtask | HTTPException | 601 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| create_subtask | IterationService | 606 | `IterationService(db)` |
| create_subtask | IterationService.get_by_id | 607 | `iteration_service.get_by_id(task.iteration_id)` |
| IterationService.get_by_id | self.db.execute | 353 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 354 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 354 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 354 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 354 | `select(Iteration)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_subtask` | `service.create_subtask` | 594 |
| external_call | `create_subtask` | `HTTPException` | 596 |
| external_call | `create_subtask` | `HTTPException` | 601 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 353 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 354 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 354 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 354 |
| external_call | `IterationService.get_by_id` | `select` | 354 |
| step_limit | `create_subtask` | `first 12 steps` | 0 |
| truncated_flow | `create_subtask` | `depth limit` | 0 |

## Behavior

This flow starts at `create_subtask` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
