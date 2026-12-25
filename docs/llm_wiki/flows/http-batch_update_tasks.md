# batch_update_tasks

**Entry point:** `batch_update_tasks` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 15 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [discussion_service](../modules/discussion_service.md)
- [identity_service](../modules/identity_service.md)
- [iteration_service](../modules/iteration_service.md)
- [models_agent](../modules/models_agent.md)
- [models_outbound_webhook](../modules/models_outbound_webhook.md)
- [mutation_versions](../modules/mutation_versions.md)
- [not_found](../modules/not_found.md)
- [schemas_task](../modules/schemas_task.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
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
    participant p11 as check_pending_prerequisites
    participant p12 as DiscussionService.enqueue
    participant p13 as ReactivationService.evaluate_waiting
    participant p14 as _refuse_open_prerequisites
    participant p15 as DeliveryDependencyService.validate_cycles
    participant p16 as DiscussionService.recipient_authorized
    participant p17 as TaskService.reserve_task_version
    participant p18 as record_shared_prerequisite_change
    participant p19 as clear_execution_evidence
    participant p20 as DeliveryDependencyService.graph
    participant p21 as _add_context_change
    participant p22 as IdentityService.context
    participant p23 as ReactivationService._evaluate_isolated
    participant p24 as ReactivationService._due
    participant p25 as lock_planning
    participant p26 as ReactivationService._save_state
    participant p27 as ReactivationService._evaluate
    participant p28 as ReactivationService._restore_state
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
    p1->>p11: check_pending_prerequisites
    p1->>p12: DiscussionService.enqueue
    p10->>p13: ReactivationService.evaluate_waiting
    p11->>p14: _refuse_open_prerequisites
    p6->>p15: DeliveryDependencyService.validate_cycles
    p12->>p16: DiscussionService.recipient_authorized
    p6->>p17: TaskService.reserve_task_version
    p6->>p18: record_shared_prerequisite_change
    p6->>p19: clear_execution_evidence
    p15->>p20: DeliveryDependencyService.graph
    p18->>p21: _add_context_change
    p16->>p22: IdentityService.context
    p13->>p23: ReactivationService._evaluate_isolated
    p23->>p24: ReactivationService._due
    p23->>p25: lock_planning
    p23->>p26: ReactivationService._save_state
    p23->>p27: ReactivationService._evaluate
    p23->>p28: ReactivationService._restore_state
    p0-->>p29: HTTPException (backend/app/routers/tasks.py:batch_update_tasks)(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: scheduler_service.schedule_iteration(iteration_id, expected_planning_revision=data.expected_planning_revision)
```

> Call sequence diagram shows 30 of 394 interactions; 364 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 93 (92 omitted); unresolved 1 of 208 (207 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | external | 3 |
| `backend/app/commands.py:command_transaction` | 13 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/commands.py:current_command` | 14 | - | external | 2 |
| `backend/app/commands.py:current_command` | 14 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 13 | - | external | 4 |
| `backend/app/commands.py:command_transaction` | 13 | - | unresolved | 17 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 23 | [backend/app/services/task_reactivation_service.py](../modules/task_reactivation_service.md) | internal | 1 |
> Omission summary shows 8 of 99 groups; 91 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 94; effect analysis evaluated: 70, partial: 0, unavailable: 24. Counts include steps omitted from the displayed trace.

Collector observations for 70 source steps with known totals: observed: 325, emitted: 325, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `batch_update_tasks` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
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
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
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
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 362 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 364 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 365 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 370 | `result.scalar_one_or_none(data not statically known)` |
| batch_update_tasks | HTTPException (backend/app/routers/tasks.py:batch_update_tasks) | 251 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 361 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 362 |
| external_call | `IterationService.get_by_id` | `select` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 364 |
| external_call | `IterationService.get_by_id` | `selectinload` | 365 |
| unresolved_call | `IterationService.get_by_id` | `result.scalar_one_or_none` | 370 |
| external_call | `batch_update_tasks` | `HTTPException` | 251 |
| step_limit | `batch_update_tasks` | `first 12 steps` | 0 |
| truncated_flow | `batch_update_tasks` | `depth limit` | 0 |

## Behavior

This flow starts at `batch_update_tasks` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

Validates the observed aggregate and task revisions, applies all selected changes and scheduling, and commits once before returning. A conflict or failed item rolls back the whole logical edit.
