# create_subtask

**Entry point:** `create_subtask` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), and 9 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [iteration_service](../modules/iteration_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [tasks](../modules/tasks.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_subtask
    participant p1 as annotate (backend/app/services/accepted_prerequisites.py)
    participant p2 as IterationService
    participant p3 as IterationService.get_by_id
    participant p4 as annotate (backend/app/services/task_approval_service.py)
    participant p5 as awaiting_merge_approvals
    participant p6 as acceptance_flags
    participant p7 as waits_for
    participant p8 as current_submissions
    participant p9 as _current
    participant p10 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p11 as stale_reasons
    participant p12 as unmet_gates
    participant p13 as _gate_view
    participant p14 as _wait_step
    participant p15 as submission_identity
    participant p16 as recorder_blockers
    participant p17 as pull_request_key
    participant p18 as next_step_for
    participant p19 as submitted_commit
    participant p20 as task_context
    participant p21 as current_submission
    participant p22 as _approved_delivery
    participant p23 as _identified
    participant p24 as acceptance_exists
    participant p25 as response_tree
    participant p26 as _latest_start_records
    participant p27 as _latest_approvals
    participant p28 as start_eligible (backend/app/services/merge_approval_service.py)
    participant p29 as HTTPException
    participant p30 as service.create_subtask
    p0->>p1: annotate (backend/app/services/accepted_prerequisites.py)
    p0->>p2: IterationService
    p0->>p3: IterationService.get_by_id
    p1->>p4: annotate (backend/app/services/task_approval_service.py)
    p1->>p5: awaiting_merge_approvals
    p1->>p6: acceptance_flags
    p4->>p7: waits_for
    p5->>p8: current_submissions
    p5->>p9: _current
    p5->>p10: start_eligible (backend/app/services/accepted_prerequisites.py)
    p9->>p11: stale_reasons
    p7->>p12: unmet_gates
    p7->>p13: _gate_view
    p7->>p14: _wait_step
    p8->>p15: submission_identity
    p13->>p16: recorder_blockers
    p15->>p17: pull_request_key
    p14->>p18: next_step_for
    p15->>p19: submitted_commit
    p11->>p20: task_context
    p11->>p21: current_submission
    p11->>p22: _approved_delivery
    p11->>p23: _identified
    p12->>p24: acceptance_exists
    p1->>p25: response_tree
    p1->>p26: _latest_start_records
    p5->>p27: _latest_approvals
    p10->>p28: start_eligible (backend/app/services/merge_approval_service.py)
    p0-->>p29: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p30: service.create_subtask(task_id, data)
```

> Call sequence diagram shows 30 of 210 interactions; 180 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 59 (58 omitted); unresolved 1 of 101 (100 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/tasks.py:create_subtask` | 1 | - | external | 2 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 7 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 7 | - | external | 3 |
| `backend/app/routers/tasks.py:create_subtask` | 1 | - | unresolved | 1 |
| `backend/app/services/accepted_prerequisites.py:response_tree` | 18 | - | external | 5 |
| `backend/app/services/accepted_prerequisites.py:response_tree` | 18 | - | unresolved | 4 |
| `backend/app/services/task_approval_service.py:annotate` | 28 | - | external | 1 |
| `backend/app/services/task_approval_service.py:waits_for` | 30 | - | unresolved | 1 |
> Omission summary shows 8 of 60 groups; 52 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 51; effect analysis evaluated: 50, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 50 source steps with known totals: observed: 212, emitted: 212, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_subtask` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.create_subtask` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/tasks.py:create_subtask)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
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
    s4["4. str (backend/app/routers/tasks.py:create_subtask)"]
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
    s1 -. "str (backend/app/routers/tasks.py:create_subtask)(e)" .-> s4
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
| `str (backend/app/routers/tasks.py:create_subtask)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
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
| create_subtask | str (backend/app/routers/tasks.py:create_subtask) | 598 | `str(e)` |
| create_subtask | HTTPException | 601 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| create_subtask | IterationService | 606 | `IterationService(db)` |
| create_subtask | IterationService.get_by_id | 607 | `iteration_service.get_by_id(task.iteration_id)` |
| IterationService.get_by_id | self.db.execute | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 362 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_subtask` | `service.create_subtask` | 594 |
| external_call | `create_subtask` | `HTTPException` | 596 |
| external_call | `create_subtask` | `HTTPException` | 601 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 361 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 362 |
| external_call | `IterationService.get_by_id` | `select` | 362 |
| step_limit | `create_subtask` | `first 12 steps` | 0 |
| truncated_flow | `create_subtask` | `depth limit` | 0 |

## Behavior

This flow starts at `create_subtask` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
