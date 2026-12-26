# get_iteration_plan_readiness

**Entry point:** `get_iteration_plan_readiness` (`http`)
**Source:** [routers_agent_planning](../modules/routers_agent_planning.md)
**Modules touched:** [agent_definition_gaps](../modules/agent_definition_gaps.md), [agent_dispatchability](../modules/agent_dispatchability.md), [agent_readiness](../modules/agent_readiness.md), and 35 more

**Complete modules touched:**

- [agent_definition_gaps](../modules/agent_definition_gaps.md)
- [agent_dispatchability](../modules/agent_dispatchability.md)
- [agent_readiness](../modules/agent_readiness.md)
- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [calendar_rules](../modules/calendar_rules.md)
- [calendar_service](../modules/calendar_service.md)
- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [dependency_order](../modules/dependency_order.md)
- [iteration_service](../modules/iteration_service.md)
- [language_service](../modules/language_service.md)
- [mcp_agent_tools](../modules/mcp_agent_tools.md)
- [not_found](../modules/not_found.md)
- [plan_checkpoints](../modules/plan_checkpoints.md)
- [query_limits](../modules/query_limits.md)
- [quota_coverage](../modules/quota_coverage.md)
- [quota_planning](../modules/quota_planning.md)
- [quota_review](../modules/quota_review.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [retained_work](../modules/retained_work.md)
- [routers_agent_planning](../modules/routers_agent_planning.md)
- [schemas_iteration](../modules/schemas_iteration.md)
- [schemas_task](../modules/schemas_task.md)
- [schemas_task_approval](../modules/schemas_task_approval.md)
- [schemas_team](../modules/schemas_team.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [system_settings_service](../modules/system_settings_service.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [team_service](../modules/team_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_iteration_plan_readiness (backend/app/routers/agent_planning.py)
    participant p1 as require_scope
    participant p2 as get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)
    participant p3 as _handle_agent_error
    participant p4 as actor_has_scope
    participant p5 as IterationService.get_planning_readiness_summary
    participant p6 as working_today
    participant p7 as included_work_ids
    participant p8 as TeamService.get_by_iteration
    participant p9 as TeamService.calculate_capacity
    participant p10 as CapacityService.schedule_issues
    participant p11 as inverted_saved_dependencies
    participant p12 as agent_definition_gaps
    participant p13 as IterationService._undispatchable_agent_rows
    participant p14 as IterationService._owner_approval_waits
    participant p15 as plan_checkpoints
    participant p16 as IterationService.closure_status
    participant p17 as current_review
    participant p18 as TeamService.get_by_id
    participant p19 as CapacityService.coverage_for
    participant p20 as review_snapshot
    participant p21 as CapacityService.calendar_status
    participant p22 as CalendarService.get_working_dates
    participant p23 as waits_for
    participant p24 as CapacityService.absence_ranges
    participant p25 as QuotaPlanner.plan
    participant p26 as load_dated_availability
    participant p27 as evaluate_agent_readiness
    participant p28 as agent_row_dispatchability
    participant p29 as HTTPException (backend/app/routers/agent…_iteration_plan_readiness)
    participant p30 as exc.detail
    p0->>p1: require_scope
    p0->>p2: get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)
    p0->>p3: _handle_agent_error
    p1->>p4: actor_has_scope
    p2->>p5: IterationService.get_planning_readiness_summary
    p5->>p6: working_today
    p5->>p7: included_work_ids
    p5->>p8: TeamService.get_by_iteration
    p5->>p9: TeamService.calculate_capacity
    p5->>p10: CapacityService.schedule_issues
    p5->>p11: inverted_saved_dependencies
    p5->>p12: agent_definition_gaps
    p5->>p13: IterationService._undispatchable_agent_rows
    p5->>p14: IterationService._owner_approval_waits
    p5->>p15: plan_checkpoints
    p5->>p16: IterationService.closure_status
    p5->>p17: current_review
    p9->>p18: TeamService.get_by_id
    p9->>p19: CapacityService.coverage_for
    p17->>p20: review_snapshot
    p9->>p21: CapacityService.calendar_status
    p9->>p22: CalendarService.get_working_dates
    p14->>p23: waits_for
    p9->>p24: CapacityService.absence_ranges
    p10->>p25: QuotaPlanner.plan
    p9->>p26: load_dated_availability
    p12->>p27: evaluate_agent_readiness
    p13->>p28: agent_row_dispatchability
    p0-->>p29: HTTPException (backend/app/routers/agent…_iteration_plan_readiness)(status_code=status.HTTP_404_NOT_FOUND, detail='Iteration not found')
    p3-->>p30: exc.detail
```

> Call sequence diagram shows 30 of 1158 interactions; 1128 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 389 (388 omitted); unresolved 1 of 511 (510 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_service.py:actor_has_scope` | 3 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/agent_service.py:actor_scopes` | 4 | - | external | 2 |
| `backend/app/services/agent_service.py:require_scope` | 2 | [backend/app/services/agent_service.py](../modules/agent_service.md) | internal | 1 |
| `backend/app/services/iteration_service.py:IterationService.get_planning_readiness_summary` | 9 | [backend/app/services/iteration_service.py](../modules/iteration_service.md) | internal | 1 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 10 | - | unresolved | 5 |
| `backend/app/services/iteration_service.py:IterationService.get_by_id` | 10 | - | external | 3 |
| `backend/app/services/work_metrics.py:working_today` | 19 | - | unresolved | 2 |
| `backend/app/services/work_metrics.py:working_today` | 19 | [backend/app/utils/time.py](../modules/time.md) | internal | 2 |
> Omission summary shows 8 of 245 groups; 237 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 259; effect analysis evaluated: 224, partial: 7, unavailable: 28. Counts include steps omitted from the displayed trace.

Collector observations for 231 source steps with known totals: observed: 1282, emitted: 1234, omitted: 48. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_iteration_plan_readiness (backend/app/routers/agent_planning.py)` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentPermissionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `IterationService.get_planning_readiness_summary` | `available` | `partial` | `available` | `17` | `12` | `5` |
| `IterationService.get_by_id` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).options(…).where(…).execution_options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_iteration_plan_readiness (backend/app/routers/agent_planning.py)"]
    s2["2. require_scope"]
    s3["3. actor_has_scope"]
    s4["4. actor_scopes"]
    s5["5. json.loads (backend/app/services/agent_service.py:actor_scopes)"]
    s6["6. isinstance (backend/app/services/agent_service.py:actor_scopes)"]
    s7["7. AgentPermissionError"]
    s8["8. get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)"]
    s9["9. IterationService.get_planning_readiness_summary"]
    s10["10. IterationService.get_by_id"]
    s11["11. self.db.execute (backend/app/services/iter…terationService.get_by_id)"]
    s12["12. select(…).options(…).where(…).execution_options"]
    s1 -->|"require_scope(actor, 'planning:read')"| s2
    s2 -->|"actor_has_scope(actor, scope)"| s3
    s3 -->|"actor_scopes(actor)"| s4
    s4 -. "json.loads (backend/app/services/agent_service.py:actor_scopes)(actor.scopes)" .-> s5
    s4 -. "isinstance (backend/app/services/agent_service.py:actor_scopes)(scopes, list)" .-> s6
    s2 -->|"AgentPermissionError(...)"| s7
    s1 -->|"get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)(db, iteration_id)"| s8
    s8 -->|"IterationService.get_planning_readiness_summary(iteration_id)"| s9
    s9 -->|"IterationService.get_by_id(iteration_id)"| s10
    s10 -. "self.db.execute (backend/app/services/iter…terationService.get_by_id)(...)" .-> s11
    s10 -. "select(…).options(…).where(…).execution_options(populate_existing=refresh)" .-> s12
    click s1 "../modules/routers_agent_planning.md"
    click s2 "../modules/agent_service.md"
    click s3 "../modules/agent_service.md"
    click s4 "../modules/agent_service.md"
    click s7 "../modules/agent_service.md"
    click s8 "../modules/mcp_agent_tools.md"
    click s9 "../modules/iteration_service.md"
    click s10 "../modules/iteration_service.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_iteration_plan_readiness (backend/app/routers/agent_planning.py)` | `iteration_id: int`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | `status` | - | `summary` |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |
| `json.loads (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `AgentPermissionError` | - | - | - | - |
| `get_iteration_plan_readiness (backend/app/mcp_agent_tools.py)` | `db: AsyncSession`, `iteration_id: int` | `IterationPlanningReadinessSummary` | - | `...` |
| `IterationService.get_planning_readiness_summary` | `iteration_id: int` | `self.db`, `Task`, `Task`, `Task`, `Task`, `Task`, `Task`, `TaskStatusModel` | `summary.quota_review` | `None`, `summary` |
| `IterationService.get_by_id` | `iteration_id: int`, `refresh: bool` | - | - | `result.scalar_one_or_none(...)` |
| `self.db.execute (backend/app/services/iter…terationService.get_by_id)` | - | - | - | - |
| `select(…).options(…).where(…).execution_options` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_iteration_plan_readiness (backend/app/routers/agent_planning.py) | require_scope | 145 | `require_scope(actor, 'planning:read')` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |
| actor_scopes | json.loads (backend/app/services/agent_service.py:actor_scopes) | 146 | `json.loads(actor.scopes)` |
| actor_scopes | isinstance (backend/app/services/agent_service.py:actor_scopes) | 149 | `isinstance(scopes, list)` |
| require_scope | AgentPermissionError | 216 | `AgentPermissionError(...)` |
| get_iteration_plan_readiness (backend/app/routers/agent_planning.py) | get_iteration_plan_readiness (backend/app/mcp_agent_tools.py) | 146 | `mcp_agent_tools.get_iteration_plan_readiness(db, iteration_id)` |
| get_iteration_plan_readiness (backend/app/mcp_agent_tools.py) | IterationService.get_planning_readiness_summary | 673 | `IterationService(db).get_planning_readiness_summary(iteration_id)` |
| IterationService.get_planning_readiness_summary | IterationService.get_by_id | 654 | `self.get_by_id(iteration_id)` |
| IterationService.get_by_id | self.db.execute (backend/app/services/iter…terationService.get_by_id) | 361 | `self.db.execute(...)` |
| IterationService.get_by_id | select(…).options(…).where(…).execution_options | 362 | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options(populate_existing=refresh)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `actor_scopes` | `json.loads` | 146 |
| external_call | `actor_scopes` | `isinstance` | 149 |
| unresolved_call | `IterationService.get_by_id` | `self.db.execute` | 361 |
| unresolved_call | `IterationService.get_by_id` | `select(Iteration).options(selectinload(Iteration.calendar), selectinload(Iteration.project)).where(Iteration.id == iteration_id).execution_options` | 362 |
| step_limit | `get_iteration_plan_readiness` | `first 12 steps` | 0 |
| truncated_flow | `get_iteration_plan_readiness` | `depth limit` | 0 |

## Behavior

This flow starts at `get_iteration_plan_readiness` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
