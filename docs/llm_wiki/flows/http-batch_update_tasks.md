# batch_update_tasks

**Entry point:** `batch_update_tasks` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [authority](../modules/authority.md), [commands](../modules/commands.md), [config](../modules/config.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), and 11 more

**Complete modules touched:**

- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [mutation_versions](../modules/mutation_versions.md)
- [schemas_task](../modules/schemas_task.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [tasks](../modules/tasks.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as batch_update_tasks
    participant p1 as command_transaction
    participant p2 as apply_batch_update_items
    participant p3 as IterationService
    participant p4 as IterationService.get_by_id
    participant p5 as lock_iterations
    participant p6 as DeliveryDependencyService.reconcile
    participant p7 as DeliveryDependencyService
    participant p8 as _raise_task_version_conflict
    participant p9 as TaskBatchUpdateResponse
    participant p10 as process_reactivation_checks
    participant p11 as DiscussionService.enqueue
    participant p12 as ReactivationService.evaluate_waiting
    participant p13 as DeliveryDependencyService.validate_cycles
    participant p14 as DiscussionService.recipient_authorized
    participant p15 as TaskService.reserve_task_version
    participant p16 as clear_execution_evidence
    participant p17 as DeliveryDependencyService.graph
    participant p18 as IdentityService.context
    participant p19 as ReactivationService._evaluate_isolated
    participant p20 as ReactivationService._due
    participant p21 as lock_planning
    participant p22 as ReactivationService._save_state
    participant p23 as ReactivationService._evaluate
    participant p24 as ReactivationService._restore_state
    participant p25 as require_mutation_revision
    participant p26 as current_command
    participant p27 as CommandState
    participant p28 as TaskUpdate
    participant p29 as HTTPException (backend/app/routers/tasks.py:batch_update_tasks)
    participant p30 as scheduler_service.schedule_iteration
    p0->>p1: command_transaction
    p0->>p2: apply_batch_update_items
    p0->>p3: IterationService
    p0->>p4: IterationService.get_by_id
    p0->>p5: lock_iterations
    p0->>p6: DeliveryDependencyService.reconcile
    p0->>p7: DeliveryDependencyService
    p0->>p8: _raise_task_version_conflict
    p0->>p9: TaskBatchUpdateResponse
    p1->>p10: process_reactivation_checks
    p1->>p11: DiscussionService.enqueue
    p10->>p12: ReactivationService.evaluate_waiting
    p6->>p13: DeliveryDependencyService.validate_cycles
    p11->>p14: DiscussionService.recipient_authorized
    p6->>p15: TaskService.reserve_task_version
    p6->>p16: clear_execution_evidence
    p13->>p17: DeliveryDependencyService.graph
    p14->>p18: IdentityService.context
    p12->>p19: ReactivationService._evaluate_isolated
    p19->>p20: ReactivationService._due
    p19->>p21: lock_planning
    p19->>p22: ReactivationService._save_state
    p19->>p23: ReactivationService._evaluate
    p19->>p24: ReactivationService._restore_state
    p5->>p25: require_mutation_revision
    p1->>p26: current_command
    p1->>p27: CommandState
    p2->>p28: TaskUpdate
    p0-->>p29: HTTPException (backend/app/routers/tasks.py:batch_update_tasks)(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: scheduler_service.schedule_iteration(iteration_id, expected_planning_revision=data.expected_planning_revision)
```

> Call sequence diagram shows 30 of 365 interactions; 335 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 90 (89 omitted); unresolved 1 of 194 (193 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | external | 3 |
| `backend/app/commands.py:current_command` | 14 | - | external | 2 |
| `backend/app/commands.py:current_command` | 14 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 13 | - | external | 4 |
| `backend/app/commands.py:command_transaction` | 13 | - | unresolved | 13 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 23 | [backend/app/services/task_reactivation_service.py](../modules/task_reactivation_service.md) | internal | 1 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 23 | - | external | 3 |
> Omission summary shows 8 of 83 groups; 75 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 82; effect analysis evaluated: 56, partial: 0, unavailable: 26. Counts include steps omitted from the displayed trace.

Collector observations for 56 source steps with known totals: observed: 280, emitted: 280, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `batch_update_tasks` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `IterationService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/tasks.py:batch_update_tasks)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. batch_update_tasks"]
    s2["2. IterationService"]
    s3["3. IterationService.get_by_id"]
    s4["4. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s5["5. select(…).options(…).where(…).execution_options"]
    s6["6. select(…).options(…).where"]
    s7["7. select(…).options"]
    s8["8. select (backend/app/services/iter…terationService.get_by_id)"]
    s9["9. selectinload"]
    s10["10. selectinload"]
    s11["11. result.scalar_one_or_none"]
    s12["12. HTTPException (backend/app/routers/tasks.py:batch_update_tasks)"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"IterationService.get_by_id(iteration_id)"| s3
    s3 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s4
    s3 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s5
    s3 -. "select(…).options(…).where(...)" .-> s6
    s3 -. "select(…).options(selectinload(...), selectinload(...))" .-> s7
    s3 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s8
    s3 -. "selectinload(Iteration.calendar)" .-> s9
    s3 -. "selectinload(Iteration.project)" .-> s10
    s3 -. "result.scalar_one_or_none(data not statically known)" .-> s11
    s1 -. "HTTPException (backend/app/routers/tasks.py:batch_update_tasks)(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s12
    click s1 "../modules/tasks.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `batch_update_tasks` | `iteration_id: int`, `data: TaskBatchUpdateRequest`, `service: Annotated[TaskService, Depends(get_task_service)]`, `scheduler_service: Annotated[SchedulerService, Depends(get_scheduler_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `TaskVersionConflictError`, `status` | - | `TaskBatchUpdateResponse(...)` |
| `IterationService` | - | - | - | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |
| `HTTPException (backend/app/routers/tasks.py:batch_update_tasks)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| batch_update_tasks | IterationService | 248 | `IterationService(db)` |
| batch_update_tasks | IterationService.get_by_id | 249 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 343 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 344 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 344 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 344 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 344 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 346 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 347 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 352 | `result.scalar_one_or_none(data not statically known)` |
| batch_update_tasks | HTTPException (backend/app/routers/tasks.py:batch_update_tasks) | 251 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 343 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 344 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 344 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 344 |
| external_call | `IterationService.get_by_id` | `select` | 344 |
| external_call | `IterationService.get_by_id` | `selectinload` | 346 |
| external_call | `IterationService.get_by_id` | `selectinload` | 347 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 352 |
| external_call | `batch_update_tasks` | `HTTPException` | 251 |
| step_limit | `batch_update_tasks` | `first 12 steps` | 0 |
| truncated_flow | `batch_update_tasks` | `depth limit` | 0 |

## Behavior

This flow starts at `batch_update_tasks` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Validates the observed aggregate and task revisions, applies all selected changes and scheduling, and commits once before returning. A conflict or failed item rolls back the whole logical edit.
