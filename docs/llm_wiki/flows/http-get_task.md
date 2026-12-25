# get_task

**Entry point:** `get_task` (`http`)
**Source:** [tasks](../modules/tasks.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 19 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [iteration_service](../modules/iteration_service.md)
- [manual_provenance_service](../modules/manual_provenance_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [not_found](../modules/not_found.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_operating_teams](../modules/schemas_operating_teams.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [tasks](../modules/tasks.md)
- [team_eligibility](../modules/team_eligibility.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_task
    participant p1 as routing_check_on_read
    participant p2 as annotate (backend/app/services/accepted_prerequisites.py)
    participant p3 as IterationService
    participant p4 as IterationService.get_by_id
    participant p5 as annotate (backend/app/services/task_approval_service.py)
    participant p6 as get_settings
    participant p7 as check_routing
    participant p8 as stored_routing_invalid_check
    participant p9 as awaiting_merge_approvals
    participant p10 as acceptance_flags
    participant p11 as waits_for
    participant p12 as current_submissions
    participant p13 as project_policy
    participant p14 as _current
    participant p15 as start_eligible (backend/app/services/accepted_prerequisites.py)
    participant p16 as resolve_project_team
    participant p17 as project_actors
    participant p18 as assignee_models
    participant p19 as _contributor_publishers
    participant p20 as _issues
    participant p21 as suggest_routing
    participant p22 as different_publisher_required
    participant p23 as stale_reasons
    participant p24 as unmet_gates
    participant p25 as _gate_view
    participant p26 as _rung_from
    participant p27 as review_history
    participant p28 as _wait_step
    participant p29 as HTTPException
    participant p30 as service.get_by_id
    p0->>p1: routing_check_on_read
    p0->>p2: annotate (backend/app/services/accepted_prerequisites.py)
    p0->>p3: IterationService
    p0->>p4: IterationService.get_by_id
    p2->>p5: annotate (backend/app/services/task_approval_service.py)
    p1->>p6: get_settings
    p1->>p7: check_routing
    p1->>p8: stored_routing_invalid_check
    p2->>p9: awaiting_merge_approvals
    p2->>p10: acceptance_flags
    p5->>p11: waits_for
    p9->>p12: current_submissions
    p7->>p13: project_policy
    p9->>p14: _current
    p9->>p15: start_eligible (backend/app/services/accepted_prerequisites.py)
    p7->>p16: resolve_project_team
    p7->>p17: project_actors
    p7->>p18: assignee_models
    p7->>p19: _contributor_publishers
    p7->>p20: _issues
    p7->>p21: suggest_routing
    p13->>p22: different_publisher_required
    p14->>p23: stale_reasons
    p11->>p24: unmet_gates
    p11->>p25: _gate_view
    p21->>p26: _rung_from
    p19->>p27: review_history
    p11->>p28: _wait_step
    p0-->>p29: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p30: service.get_by_id(task_id)
```

> Call sequence diagram shows 30 of 499 interactions; 469 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 115 (114 omitted); unresolved 1 of 250 (249 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 5 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 5 | - | external | 3 |
| `backend/app/routers/tasks.py:get_task` | 1 | - | unresolved | 1 |
| `backend/app/services/task_routing_service.py:routing_check_on_read` | 15 | - | external | 1 |
| `backend/app/services/task_routing_service.py:routing_check_on_read` | 15 | - | unresolved | 3 |
| `backend/app/config.py:get_settings` | 19 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/services/task_routing_service.py:check_routing` | 22 | [backend/app/schemas/task_routing.py](../modules/task_routing.md) | internal | 5 |
| `backend/app/services/task_routing_service.py:check_routing` | 22 | - | external | 5 |
> Omission summary shows 8 of 137 groups; 129 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 135; effect analysis evaluated: 106, partial: 4, unavailable: 25. Counts include steps omitted from the displayed trace.

Collector observations for 110 source steps with known totals: observed: 574, emitted: 565, omitted: 9. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_task` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.get_by_id` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationService` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `selectinload` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_task"]
    s2["2. service.get_by_id"]
    s3["3. HTTPException"]
    s4["4. IterationService"]
    s5["5. IterationService.get_by_id"]
    s6["6. self.db.execute"]
    s7["7. select(…).options(…).where(…).execution_options"]
    s8["8. select(…).options(…).where"]
    s9["9. select(…).options"]
    s10["10. select (backend/app/services/iter…terationService.get_by_id)"]
    s11["11. selectinload"]
    s12["12. selectinload"]
    s1 -. "service.get_by_id(task_id)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s3
    s1 -->|"IterationService(db)"| s4
    s1 -->|"IterationService.get_by_id(task.iteration_id)"| s5
    s5 -. "self.db.execute(...)" .-> s6
    s5 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s7
    s5 -. "select(…).options(…).where(...)" .-> s8
    s5 -. "select(…).options(selectinload(...), selectinload(...))" .-> s9
    s5 -. "select (backend/app/services/iter…terationService.get_by_id)(Iteration)" .-> s10
    s5 -. "selectinload(Iteration.calendar)" .-> s11
    s5 -. "selectinload(Iteration.project)" .-> s12
    click s1 "../modules/tasks.md"
    click s4 "../modules/iteration_service.md"
    click s5 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_task` | `task_id: int`, `service: Annotated[TaskService, Depends(get_task_service)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | `response.routing_check` | `response` |
| `service.get_by_id` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `IterationService` | `db: AsyncSession` | - | `self.db` | - |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |
| `select(…).options(…).where` | - | - | - | - |
| `select(…).options` | - | - | - | - |
| `select (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `selectinload` | - | - | - | - |
| `selectinload` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_task | service.get_by_id | 301 | `service.get_by_id(task_id)` |
| get_task | HTTPException | 303 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| get_task | IterationService | 308 | `IterationService(db)` |
| get_task | IterationService.get_by_id | 309 | `iteration_service.get_by_id(task.iteration_id)` |
| IterationService.get_by_id | self.db.execute | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |
| IterationService.get_by_id | select(…).options(…).where | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(...)` |
| IterationService.get_by_id | select(…).options | 362 | `select(Iteration).options(selectinload(...), selectinload(...))` |
| IterationService.get_by_id | select (backend/app/services/iter…terationService.get_by_id) | 362 | `select(Iteration)` |
| IterationService.get_by_id | selectinload | 364 | `selectinload(Iteration.calendar)` |
| IterationService.get_by_id | selectinload | 365 | `selectinload(Iteration.project)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_task` | `service.get_by_id` | 301 |
| external_call | `get_task` | `HTTPException` | 303 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 361 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where` | 362 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options` | 362 |
| external_call | `IterationService.get_by_id` | `select` | 362 |
| external_call | `IterationService.get_by_id` | `selectinload` | 364 |
| external_call | `IterationService.get_by_id` | `selectinload` | 365 |
| step_limit | `get_task` | `first 12 steps` | 0 |
| truncated_flow | `get_task` | `depth limit` | 0 |

## Behavior

This flow starts at `get_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
