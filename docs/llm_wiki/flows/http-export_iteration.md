# export_iteration

**Entry point:** `export_iteration` (`http`)
**Source:** [export](../modules/export.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [export](../modules/export.md), [iteration_service](../modules/iteration_service.md), and 10 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [export](../modules/export.md)
- [iteration_service](../modules/iteration_service.md)
- [query_limits](../modules/query_limits.md)
- [schemas_team](../modules/schemas_team.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_display_state](../modules/task_display_state.md)
- [task_hierarchy_service](../modules/task_hierarchy_service.md)
- [task_service](../modules/task_service.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as export_iteration
    participant p1 as TaskService.get_by_iteration
    participant p2 as TeamService.get_by_iteration
    participant p3 as aggregate_metrics
    participant p4 as _task_to_export
    participant p5 as IterationService
    participant p6 as IterationService.get_by_id
    participant p7 as TaskService
    participant p8 as TeamService
    participant p9 as TaskService._task_graph_query
    participant p10 as _scope_conditions
    participant p11 as TaskService._load_iteration_tree
    participant p12 as TeamService._attach_assignee_profiles
    participant p13 as working_today
    participant p14 as state_clause
    participant p15 as acceptance_exists
    participant p16 as displayed_state_expression
    participant p17 as TaskHierarchyService._load_iteration_tree
    participant p18 as qualifying_acceptance
    participant p19 as _independent_verdict
    participant p20 as json_text_field
    participant p21 as reviewer_contributed
    participant p22 as utc_now
    participant p23 as TeamService._member_options
    participant p24 as CollectionLimitExceededError
    participant p25 as HierarchyScopeError
    participant p26 as TaskHierarchyService._task_graph_query
    participant p27 as internal_authority
    participant p28 as validate_state_filter
    participant p29 as HTTPException
    participant p30 as (…).all (backend/app/routers/export.py:export_iteration)
    p0->>p1: TaskService.get_by_iteration
    p0->>p2: TeamService.get_by_iteration
    p0->>p3: aggregate_metrics
    p0->>p4: _task_to_export
    p0->>p5: IterationService
    p0->>p6: IterationService.get_by_id
    p0->>p7: TaskService
    p0->>p8: TeamService
    p1->>p9: TaskService._task_graph_query
    p3->>p10: _scope_conditions
    p1->>p11: TaskService._load_iteration_tree
    p2->>p12: TeamService._attach_assignee_profiles
    p3->>p13: working_today
    p3->>p14: state_clause
    p3->>p15: acceptance_exists
    p3->>p16: displayed_state_expression
    p11->>p17: TaskHierarchyService._load_iteration_tree
    p15->>p18: qualifying_acceptance
    p18->>p19: _independent_verdict
    p19->>p20: json_text_field
    p19->>p21: reviewer_contributed
    p3->>p22: utc_now
    p2->>p23: TeamService._member_options
    p1->>p24: CollectionLimitExceededError
    p3->>p25: HierarchyScopeError
    p9->>p26: TaskHierarchyService._task_graph_query
    p12->>p27: internal_authority
    p14->>p28: validate_state_filter
    p0-->>p29: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: (…).all (backend/app/routers/export.py:export_iteration)
```

> Call sequence diagram shows 30 of 593 interactions; 563 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 209 (208 omitted); unresolved 1 of 317 (316 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 3 | - | external | 3 |
| `backend/app/services/task_service.py:TaskService.get_by_iteration` | 14 | - | unresolved | 6 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | unresolved | 6 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._task_graph_query` | 19 | - | external | 8 |
| `backend/app/services/task_service.py:TaskService._task_graph_query` | 18 | [backend/app/services/task_hierarchy_service.py](../modules/task_hierarchy_service.md) | internal | 1 |
| `backend/app/services/task_service.py:TaskService.get_by_iteration` | 14 | - | external | 2 |
| `backend/app/services/task_hierarchy_service.py:TaskHierarchyService._load_iteration_tree` | 42 | - | unresolved | 20 |
> Omission summary shows 8 of 69 groups; 61 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 68; effect analysis evaluated: 60, partial: 1, unavailable: 7. Counts include steps omitted from the displayed trace.

Collector observations for 61 source steps with known totals: observed: 292, emitted: 288, omitted: 4. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `export_iteration` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `result.scalar_one_or_none` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. export_iteration"]
    s2["2. IterationService"]
    s3["3. IterationService.get_by_id"]
    s4["4. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s5["5. select(…).options(…).where(…).execution_options"]
    s6["6. select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)"]
    s7["7. select(…).options (backend/app/services/iter…terationService.get_by_id)"]
    s8["8. select (backend/app/services/iter…terationService.get_by_id)"]
    s9["9. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s10["10. selectinload (backend/app/services/iter…terationService.get_by_id)"]
    s11["11. result.scalar_one_or_none"]
    s12["12. HTTPException"]
    s1 -->|"IterationService(db)"| s2
    s1 -->|"IterationService.get_by_id(iteration_id)"| s3
    s3 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s4
    s3 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s5
    s3 -. "select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)(...)" .-> s6
    s3 -. "select(…).options (backend/app/services/iter…terationService.get_by_id)(selectinload(...), selectinload(...))" .-> s7
    s3 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s8
    s3 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.calendar)" .-> s9
    s3 -. "selectinload (backend/app/services/iter…terationService.get_by_id)(Iteration.project)" .-> s10
    s3 -. "result.scalar_one_or_none(data not statically known)" .-> s11
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s12
    click s1 "../modules/export.md"
    click s2 "../modules/iteration_service.md"
    click s3 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `export_iteration` | `iteration_id: int`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status`, `MAX_SYNC_EXPORT_TASKS` | - | `JSONResponse(...)` |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `result.scalar_one_or_none` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| export_iteration | IterationService | 93 | `IterationService(db)` |
| export_iteration | IterationService.get_by_id | 94 | `iteration_service.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 359 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where (backend/app/services/iter…terationService.get_by_id) | 360 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options (backend/app/services/iter…terationService.get_by_id) | 360 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 360 | `select(Iteration)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 362 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload (backend/app/services/iter…terationService.get_by_id) | 363 | `selectinload(Iteration.project)` |
| IterationService.get_by_id | result.scalar_one_or_none | 368 | `result.scalar_one_or_none(data not statically known)` |
| export_iteration | HTTPException | 97 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |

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
| external_call | `export_iteration` | `HTTPException` | 97 |
| step_limit | `export_iteration` | `first 12 steps` | 0 |

## Behavior

This flow starts at `export_iteration` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
