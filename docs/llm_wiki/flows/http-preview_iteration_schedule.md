# preview_iteration_schedule

**Entry point:** `preview_iteration_schedule` (`http`)
**Source:** [routers_gantt](../modules/routers_gantt.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 20 more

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
- [query_limits](../modules/query_limits.md)
- [routers_gantt](../modules/routers_gantt.md)
- [schemas_gantt](../modules/schemas_gantt.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_reactivation_service](../modules/task_reactivation_service.md)
- [task_service](../modules/task_service.md)
- [tasks](../modules/tasks.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_iteration_schedule
    participant p1 as command_transaction
    participant p2 as apply_batch_update_items
    participant p3 as TaskService.get_by_iteration
    participant p4 as _task_to_gantt
    participant p5 as IterationService
    participant p6 as TaskService
    participant p7 as IterationService.get_by_id
    participant p8 as lock_iterations
    participant p9 as _overdue_task_ids
    participant p10 as SchedulePreviewResponse
    participant p11 as TaskService._task_graph_query
    participant p12 as process_reactivation_checks
    participant p13 as task_signals
    participant p14 as DeliveryDependencyService.reconcile
    participant p15 as TaskService._load_iteration_tree
    participant p16 as check_pending_prerequisites
    participant p17 as DiscussionService.enqueue
    participant p18 as TaskHierarchyService._load_iteration_tree
    participant p19 as working_today
    participant p20 as ReactivationService.evaluate_waiting
    participant p21 as _refuse_open_prerequisites
    participant p22 as DeliveryDependencyService.validate_cycles
    participant p23 as DiscussionService.recipient_authorized
    participant p24 as TaskService.reserve_task_version
    participant p25 as record_shared_prerequisite_change
    participant p26 as clear_execution_evidence
    participant p27 as DeliveryDependencyService.graph
    participant p28 as _add_context_change
    participant p29 as HTTPException
    participant p30 as service.schedule_iteration
    p0->>p1: command_transaction
    p0->>p2: apply_batch_update_items
    p0->>p3: TaskService.get_by_iteration
    p0->>p4: _task_to_gantt
    p0->>p5: IterationService
    p0->>p6: TaskService
    p0->>p7: IterationService.get_by_id
    p0->>p8: lock_iterations
    p0->>p9: _overdue_task_ids
    p0->>p10: SchedulePreviewResponse
    p3->>p11: TaskService._task_graph_query
    p1->>p12: process_reactivation_checks
    p4->>p13: task_signals
    p1->>p14: DeliveryDependencyService.reconcile
    p3->>p15: TaskService._load_iteration_tree
    p1->>p16: check_pending_prerequisites
    p1->>p17: DiscussionService.enqueue
    p15->>p18: TaskHierarchyService._load_iteration_tree
    p13->>p19: working_today
    p12->>p20: ReactivationService.evaluate_waiting
    p16->>p21: _refuse_open_prerequisites
    p14->>p22: DeliveryDependencyService.validate_cycles
    p17->>p23: DiscussionService.recipient_authorized
    p14->>p24: TaskService.reserve_task_version
    p14->>p25: record_shared_prerequisite_change
    p14->>p26: clear_execution_evidence
    p22->>p27: DeliveryDependencyService.graph
    p25->>p28: _add_context_change
    p0-->>p29: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: service.schedule_iteration(iteration_id, commit=False, expected_planning_revision=data.expected_planning_revision, check_publish=True)
```

> Call sequence diagram shows 30 of 515 interactions; 485 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 143 (142 omitted); unresolved 1 of 257 (256 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 4 | - | external | 3 |
| `backend/app/commands.py:command_transaction` | 14 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/commands.py:current_command` | 15 | - | external | 2 |
| `backend/app/commands.py:current_command` | 15 | - | unresolved | 1 |
| `backend/app/commands.py:command_transaction` | 14 | - | external | 4 |
| `backend/app/commands.py:command_transaction` | 14 | - | unresolved | 17 |
| `backend/app/services/task_reactivation_service.py:process_reactivation_checks` | 24 | [backend/app/services/task_reactivation_service.py](../modules/task_reactivation_service.md) | internal | 1 |
> Omission summary shows 8 of 125 groups; 117 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 116; effect analysis evaluated: 85, partial: 0, unavailable: 31. Counts include steps omitted from the displayed trace.

Collector observations for 85 source steps with known totals: observed: 397, emitted: 397, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_iteration_schedule` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `TaskService` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_iteration_schedule"]
    s2["2. IterationService"]
    s3["3. TaskService"]
    s4["4. IterationService.get_by_id"]
    s5["5. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s6["6. select(…).options(…).where(…).execution_options"]
    s7["7. select(…).options(…).where"]
    s8["8. select(…).options"]
    s9["9. select (backend/app/services/iter…terationService.get_by_id)"]
    s10["10. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s11["11. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s12["12. result.scalar_one_or_none"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"TaskService(db)"| s3
    s1 -->|"IterationService.get_by_id(iteration_id)"| s4
    s4 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s5
    s4 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s6
    s4 -. "select(…).options(…).where(...)" .-> s7
    s4 -. "select(…).options(selectinload(...), selectinload(...))" .-> s8
    s4 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s9
    s4 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.calendar)" .-> s10
    s4 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.project)" .-> s11
    s4 -. "result.scalar_one_or_none(data not statically known)" .-> s12
    b0["mutation gantt_tasks.append"]
    s1 -. "mutation gantt_tasks.append" .-> b0
    click s1 "../modules/routers_gantt.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/task_service.md"
    click s4 "../modules/iteration_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_iteration_schedule` | `iteration_id: int`, `data: SchedulePreviewRequest`, `service: Annotated[SchedulerService, Depends(get_scheduler_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `status`, `status` | - | `SchedulePreviewResponse(...)` |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `TaskService` | `db: AsyncSession` | - | `self.db`, `self.agent_capability_slugs`, `self._status_service`, `self._import_service` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_iteration_schedule | IterationService | 73 | `IterationService(db)` |
| preview_iteration_schedule | TaskService | 74 | `TaskService(db)` |
| preview_iteration_schedule | IterationService.get_by_id | 75 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 360 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 360 | `select(Iteration)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 362 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 363 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 368 | `result.scalar_one_or_none(data not statically known)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `gantt_tasks.append` | `preview_iteration_schedule` | 103 |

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
| step_limit | `preview_iteration_schedule` | `first 12 steps` | 0 |
| truncated_flow | `preview_iteration_schedule` | `depth limit` | 0 |

## Behavior

Applies sandbox inputs and the real scheduler inside a rollback-only owner. The result carries observed iteration and shared planning revisions plus capacity constraints. Domain rows, current versions, recovery retention and notification intents are all rolled back.
