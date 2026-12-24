# update_task

**Entry point:** `update_task` (`http`)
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
    participant p0 as update_task
    participant p1 as annotate
    participant p2 as _raise_task_version_conflict
    participant p3 as IterationService
    participant p4 as IterationService.get_by_id
    participant p5 as awaiting_merge_approvals
    participant p6 as acceptance_flags
    participant p7 as current_submissions
    participant p8 as _current
    participant p9 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p10 as stale_reasons
    participant p11 as submission_identity
    participant p12 as pull_request_key
    participant p13 as submitted_commit
    participant p14 as task_context
    participant p15 as current_submission
    participant p16 as response_tree
    participant p17 as _latest_start_records
    participant p18 as _latest_approvals
    participant p19 as start_eligible (backend/app/services/merge_approval_service.py)
    participant p20 as _sha
    participant p21 as digest
    participant p22 as parse_github_url
    participant p23 as HTTPException (backend/app/routers/tasks.py:update_task)
    participant p24 as service.update
    participant p25 as str
    participant p26 as service.task_to_response
    participant p27 as HTTPException (backend/app/routers/tasks…ise_task_version_conflict)
    participant p28 as self.db.execute
    participant p29 as exc.detail
    p0->>p1: annotate
    p0->>p2: _raise_task_version_conflict
    p0->>p3: IterationService
    p0->>p4: IterationService.get_by_id
    p1->>p5: awaiting_merge_approvals
    p1->>p6: acceptance_flags
    p5->>p7: current_submissions
    p5->>p8: _current
    p5->>p9: start_eligible (backend/app/services/accepted_prerequisites.py)
    p8->>p10: stale_reasons
    p7->>p11: submission_identity
    p11->>p12: pull_request_key
    p11->>p13: submitted_commit
    p10->>p14: task_context
    p10->>p15: current_submission
    p1->>p16: response_tree
    p1->>p17: _latest_start_records
    p5->>p18: _latest_approvals
    p9->>p19: start_eligible (backend/app/services/merge_approval_service.py)
    p13->>p20: _sha
    p14->>p21: digest
    p12->>p22: parse_github_url
    p0-->>p23: HTTPException (backend/app/routers/tasks.py:update_task)(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p24: service.update(task_id, data)
    p0-->>p25: str(e)
    p0-->>p23: HTTPException (backend/app/routers/tasks.py:update_task)(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p26: service.task_to_response(task, ...)
    p2-->>p27: HTTPException (backend/app/routers/tasks…ise_task_version_conflict)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p4-->>p28: self.db.execute(...)
    p2-->>p29: exc.detail
```

> Call sequence diagram shows 30 of 134 interactions; 104 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 37 (33 omitted); unresolved 4 of 70 (66 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 10 | - | unresolved | 4 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 10 | - | external | 3 |
| `backend/app/services/accepted_prerequisites.py:response_tree` | 21 | - | external | 5 |
| `backend/app/services/accepted_prerequisites.py:response_tree` | 21 | - | unresolved | 4 |
| `backend/app/services/accepted_prerequisites.py:annotate` | 20 | - | unresolved | 10 |
| `backend/app/services/accepted_prerequisites.py:annotate` | 20 | - | external | 4 |
| `backend/app/services/accepted_prerequisites.py:_latest_start_records` | 36 | - | unresolved | 7 |
| `backend/app/services/accepted_prerequisites.py:_latest_start_records` | 36 | - | external | 4 |
> Omission summary shows 8 of 27 groups; 19 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 28; effect analysis evaluated: 28, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 28 source steps with known totals: observed: 123, emitted: 123, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. update_task"]
    s2["2. service.update"]
    s3["3. _raise_task_version_conflict"]
    s4["4. HTTPException (backend/app/routers/tasks…ise_task_version_conflict)"]
    s5["5. exc.detail"]
    s6["6. HTTPException (backend/app/routers/tasks.py:update_task)"]
    s7["7. str"]
    s8["8. HTTPException (backend/app/routers/tasks.py:update_task)"]
    s9["9. IterationService"]
    s10["10. IterationService.get_by_id"]
    s11["11. self.db.execute"]
    s12["12. select(…).options(…).where(…).execution_options"]
    s1 -. "service.update(task_id, data)" .-> s2
    s1 -->|"_raise_task_version_conflict(exc)"| s3
    s3 -. "HTTPException (backend/app/routers/tasks…ise_task_version_conflict)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    s1 -. "HTTPException (backend/app/routers/tasks.py:update_task)(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))" .-> s6
    s1 -. "str(e)" .-> s7
    s1 -. "HTTPException (backend/app/routers/tasks.py:update_task)(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s8
    s1 -->|"IterationService(db)"| s9
    s1 -->|"IterationService.get_by_id(task.iteration_id)"| s10
    s10 -. "self.db.execute(...)" .-> s11
    s10 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s12
    b0["mutation service.update"]
    s1 -. "mutation service.update" .-> b0
    click s1 "../modules/tasks.md"
    click s3 "../modules/tasks.md"
    click s9 "../modules/iteration_service.md"
    click s10 "../modules/iteration_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `update_task` | `task_id: int`, `data: TaskUpdate`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `TaskVersionConflictError`, `status`, `status` | - | `response` |
| `service.update` | - | - | - | - |
| `_raise_task_version_conflict` | `exc: TaskVersionConflictError` | `status` | - | - |
| `HTTPException (backend/app/routers/tasks…ise_task_version_conflict)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/tasks.py:update_task)` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException (backend/app/routers/tasks.py:update_task)` | - | - | - | - |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| update_task | service.update | 347 | `service.update(task_id, data)` |
| update_task | _raise_task_version_conflict | 349 | `_raise_task_version_conflict(exc)` |
| _raise_task_version_conflict | HTTPException (backend/app/routers/tasks…ise_task_version_conflict) | 61 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _raise_task_version_conflict | exc.detail | 63 | `exc.detail(data not statically known)` |
| update_task | HTTPException (backend/app/routers/tasks.py:update_task) | 351 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))` |
| update_task | str | 353 | `str(e)` |
| update_task | HTTPException (backend/app/routers/tasks.py:update_task) | 356 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| update_task | IterationService | 361 | `IterationService(db)` |
| update_task | IterationService.get_by_id | 362 | `iteration_service.get_by_id(task.iteration_id)` |
| IterationService.get_by_id | self.db.execute | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `service.update` | `update_task` | 347 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_raise_task_version_conflict` | `HTTPException` | 61 |
| unresolved_call | `_raise_task_version_conflict` | `exc.detail` | 63 |
| external_call | `update_task` | `HTTPException` | 351 |
| external_call | `update_task` | `HTTPException` | 356 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 359 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 360 |
| step_limit | `update_task` | `first 12 steps` | 0 |
| truncated_flow | `update_task` | `depth limit` | 0 |

## Behavior

This flow starts at `update_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Backlog project changes require edit permission in both scopes. Project locks are acquired in ascending ID order and the task scope is rechecked before writing. The complete subtree must have no incoming or outgoing dependency across its boundary. Both backlogs receive transactional recovery points, descendants reserve one version per command, and rejected moves roll everything back. Actual dependency changes invalidate current progress and acceptance through general updates and individual add/remove commands. Immutable evidence history remains available, a command reserves one task version, and no-op dependency requests retain their current version. Locked graph relationships are loaded explicitly before applying a dependency update.
