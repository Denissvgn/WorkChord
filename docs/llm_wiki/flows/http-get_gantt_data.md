# get_gantt_data

**Entry point:** `get_gantt_data` (`http`)
**Source:** [routers_gantt](../modules/routers_gantt.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_dispatchability](../modules/agent_dispatchability.md), [agent_routing_policy](../modules/agent_routing_policy.md), and 38 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_routing_policy](../modules/agent_routing_policy.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [calendar_rules](../modules/calendar_rules.md)
- [calendar_service](../modules/calendar_service.md)
- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [dependency_order](../modules/dependency_order.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [iteration_service](../modules/iteration_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [not_found](../modules/not_found.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [quota_planning](../modules/quota_planning.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_work](../modules/retained_work.md)
- [routers_gantt](../modules/routers_gantt.md)
- [scheduler_service](../modules/scheduler_service.md)
- [schemas_calendar](../modules/schemas_calendar.md)
- [schemas_gantt](../modules/schemas_gantt.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [schemas_team](../modules/schemas_team.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [subscription_learning](../modules/subscription_learning.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_service](../modules/task_service.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_gantt_data
    participant p1 as TaskService.get_by_iteration
    participant p2 as TeamService.get_by_iteration
    participant p3 as CalendarService.calculate_working_days
    participant p4 as AnnualCalendars.for_iteration
    participant p5 as _task_to_gantt
    participant p6 as inverted_saved_dependencies
    participant p7 as annotate (backend/app/services/accepted_prerequisites.py)
    participant p8 as SchedulerService.saved_row_days
    participant p9 as IterationService
    participant p10 as TaskService
    participant p11 as TeamService
    participant p12 as IterationService.get_by_id
    participant p13 as CalendarService
    participant p14 as _overdue_task_ids
    participant p15 as dates_within
    participant p16 as GanttResponse
    participant p17 as IterationResponse
    participant p18 as stored_released_hours
    participant p19 as SchedulerService
    participant p20 as included_work_ids
    participant p21 as annotate (backend/app/services/task_approval_service.py)
    participant p22 as TaskService._task_graph_query
    participant p23 as CapacityService.coverage_and_absences
    participant p24 as task_signals
    participant p25 as load_dated_availability
    participant p26 as QuotaPlanner.quota_rows
    participant p27 as TaskService._load_iteration_tree
    participant p28 as TeamService._attach_assignee_profiles
    participant p29 as HTTPException
    participant p30 as IterationProjectSummary.model_validate
    p0->>p1: TaskService.get_by_iteration
    p0->>p2: TeamService.get_by_iteration
    p0->>p3: CalendarService.calculate_working_days
    p0->>p4: AnnualCalendars.for_iteration
    p0->>p5: _task_to_gantt
    p0->>p6: inverted_saved_dependencies
    p0->>p7: annotate (backend/app/services/accepted_prerequisites.py)
    p0->>p8: SchedulerService.saved_row_days
    p0->>p9: IterationService
    p0->>p10: TaskService
    p0->>p11: TeamService
    p0->>p12: IterationService.get_by_id
    p0->>p13: CalendarService
    p0->>p14: _overdue_task_ids
    p0->>p15: dates_within
    p0->>p16: GanttResponse
    p0->>p17: IterationResponse
    p0->>p18: stored_released_hours
    p0->>p19: SchedulerService
    p6->>p20: included_work_ids
    p7->>p21: annotate (backend/app/services/task_approval_service.py)
    p1->>p22: TaskService._task_graph_query
    p8->>p23: CapacityService.coverage_and_absences
    p5->>p24: task_signals
    p8->>p25: load_dated_availability
    p8->>p26: QuotaPlanner.quota_rows
    p1->>p27: TaskService._load_iteration_tree
    p2->>p28: TeamService._attach_assignee_profiles
    p0-->>p29: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: IterationProjectSummary.model_validate(iteration.project)
```

> Call sequence diagram shows 30 of 856 interactions; 826 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 252 (251 omitted); unresolved 1 of 416 (415 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 5 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 5 | - | external | 3 |
| `backend/app/services/task_service.py:TaskService.get_by_iteration` | 14 | - | unresolved | 6 |
| `backend/app/services/task_service.py:TaskService._task_graph_query` | 18 | [backend/app/services/task_hierarchy_service.py](../modules/task_hierarchy_service.md) | internal | 2 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | unresolved | 6 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | external | 8 |
| `backend/app/services/task_service.py:TaskService.get_by_iteration` | 14 | - | external | 2 |
| `backend/app/services/task_service.py:TaskService.get_by_iteration` | 14 | [backend/app/query_limits.py](../modules/query_limits.md) | internal | 1 |
> Omission summary shows 8 of 221 groups; 213 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 189; effect analysis evaluated: 155, partial: 4, unavailable: 30. Counts include steps omitted from the displayed trace.

Collector observations for 159 source steps with known totals: observed: 829, emitted: 801, omitted: 28. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_gantt_data` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `TaskService` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `TeamService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_gantt_data"]
    s2["2. IterationService"]
    s3["3. TaskService"]
    s4["4. TeamService"]
    s5["5. IterationService.get_by_id"]
    s6["6. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s7["7. select(…).options(…).where(…).execution_options"]
    s8["8. select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)"]
    s9["9. select(…).options (backend/app/services/iter…terationService.get_by_id)"]
    s10["10. select (backend/app/services/iter…terationService.get_by_id)"]
    s11["11. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s12["12. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"TaskService(db)"| s3
    s1 -->|"TeamService(db)"| s4
    s1 -->|"IterationService.get_by_id(iteration_id)"| s5
    s5 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s6
    s5 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s7
    s5 -. "select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)(...)" .-> s8
    s5 -. "select(…).options (backend/app/services/iter…terationService.get_by_id)(selectinload(...), selectinload(...))" .-> s9
    s5 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s10
    s5 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.calendar)" .-> s11
    s5 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.project)" .-> s12
    b0["mutation gantt_tasks.append"]
    s1 -. "mutation gantt_tasks.append" .-> b0
    b1["mutation pending.pop"]
    s1 -. "mutation pending.pop" .-> b1
    b2["mutation pending.extend"]
    s1 -. "mutation pending.extend" .-> b2
    b3["mutation vacation_dates.update"]
    s1 -. "mutation vacation_dates.update" .-> b3
    click s1 "../modules/routers_gantt.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/task_service.md"
    click s4 "../modules/team_service.md"
    click s5 "../modules/iteration_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
    class b2 boundary
    class b3 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_gantt_data` | `iteration_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | `node.has_inverted_dependency`, `member_vacations[...]` | `GanttResponse(...)` |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `TaskService` | `db: AsyncSession` | - | `self.db`, `self.agent_capability_slugs`, `self._status_service`, `self._import_service` | - |
| `TeamService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_gantt_data | IterationService | 140 | `IterationService(db)` |
| get_gantt_data | TaskService | 141 | `TaskService(db)` |
| get_gantt_data | TeamService | 142 | `TeamService(db)` |
| get_gantt_data | IterationService.get_by_id | 147 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 364 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 365 | `selectinload(Iteration.project)` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `gantt_tasks.append` | `get_gantt_data` | 182 |
| mutation | `pending.pop` | `get_gantt_data` | 191 |
| mutation | `pending.extend` | `get_gantt_data` | 193 |
| mutation | `vacation_dates.update` | `get_gantt_data` | 212 |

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
| step_limit | `get_gantt_data` | `first 12 steps` | 0 |
| truncated_flow | `get_gantt_data` | `depth limit` | 0 |

## Behavior

This flow starts at `get_gantt_data` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
