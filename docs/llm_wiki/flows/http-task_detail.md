# task_detail

**Entry point:** `task_detail` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [authority](../modules/authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 22 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [review_provenance](../modules/review_provenance.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [sql_semantics](../modules/sql_semantics.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_detail](../modules/task_detail.md)
- [task_detail_service](../modules/task_detail_service.md)
- [task_display_state](../modules/task_display_state.md)
- [task_postponement_service](../modules/task_postponement_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_routing](../modules/task_routing.md)
- [task_routing_service](../modules/task_routing_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_detail
    participant p1 as TaskDetailService.detail
    participant p2 as domain_result
    participant p3 as TaskDetailService
    participant p4 as require_project
    participant p5 as TaskService.load_owner_names
    participant p6 as TaskService.task_to_response
    participant p7 as TaskDetailService._policy_flags
    participant p8 as routing_check_on_read
    participant p9 as merge_hold
    participant p10 as TaskDetailService.page
    participant p11 as TaskDetailService.references
    participant p12 as postponement_record
    participant p13 as current_submission
    participant p14 as get_settings
    participant p15 as GitHubReconciliationService._pull_links
    participant p16 as _hold
    participant p17 as displayed_state_expression
    participant p18 as task_signals
    participant p19 as check_routing
    participant p20 as acceptance_exists
    participant p21 as evaluate_agent_readiness
    participant p22 as ExternalLinkService.task_links_to_response
    participant p23 as working_today
    participant p24 as ExternalLinkService.link_to_response
    participant p25 as ExternalLinkService.legacy_task_link_response
    participant p26 as ExternalLinkService.iter_task_pull_links
    participant p27 as project_policy
    participant p28 as _add_criterion
    participant p29 as HTTPException
    participant p30 as self.db.scalar
    p0->>p1: TaskDetailService.detail
    p0->>p2: domain_result
    p0->>p3: TaskDetailService
    p1->>p4: require_project
    p1->>p5: TaskService.load_owner_names
    p1->>p6: TaskService.task_to_response
    p1->>p7: TaskDetailService._policy_flags
    p1->>p8: routing_check_on_read
    p1->>p9: merge_hold
    p1->>p10: TaskDetailService.page
    p1->>p11: TaskDetailService.references
    p1->>p12: postponement_record
    p9->>p13: current_submission
    p4->>p14: get_settings
    p9->>p15: GitHubReconciliationService._pull_links
    p9->>p16: _hold
    p11->>p17: displayed_state_expression
    p6->>p18: task_signals
    p8->>p19: check_routing
    p11->>p20: acceptance_exists
    p6->>p21: evaluate_agent_readiness
    p6->>p22: ExternalLinkService.task_links_to_response
    p18->>p23: working_today
    p22->>p24: ExternalLinkService.link_to_response
    p22->>p25: ExternalLinkService.legacy_task_link_response
    p15->>p26: ExternalLinkService.iter_task_pull_links
    p19->>p27: project_policy
    p21->>p28: _add_criterion
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar(...)
```

> Call sequence diagram shows 30 of 573 interactions; 543 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 152 (151 omitted); unresolved 1 of 269 (268 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 1 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 5 |
| `backend/app/services/task_detail_service.py:TaskDetailService.detail` | 10 | - | unresolved | 14 |
| `backend/app/services/task_detail_service.py:TaskDetailService.detail` | 10 | - | external | 14 |
| `backend/app/authority.py:require_project` | 22 | - | unresolved | 2 |
| `backend/app/config.py:get_settings` | 24 | [backend/app/config.py](../modules/config.md) | internal | 1 |
| `backend/app/authority.py:require_project` | 22 | [backend/app/authority.py](../modules/authority.md) | internal | 2 |
| `backend/app/services/task_service.py:TaskService.load_owner_names` | 29 | [backend/app/authority.py](../modules/authority.md) | internal | 3 |
> Omission summary shows 8 of 153 groups; 145 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 153; effect analysis evaluated: 114, partial: 2, unavailable: 37. Counts include steps omitted from the displayed trace.

Collector observations for 116 source steps with known totals: observed: 643, emitted: 640, omitted: 3. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_detail` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskDetailService.detail` | `available` | `partial` | `available` | `23` | `22` | `1` |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_detail"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. str (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. HTTPException"]
    s8["8. str (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. HTTPException"]
    s10["10. TaskDetailService.detail"]
    s11["11. self.db.scalar"]
    s12["12. select(…).where(…).options"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(404, detail=str(...))" .-> s5
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s6
    s2 -. "HTTPException(422, detail=[...])" .-> s7
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s8
    s2 -. "HTTPException(404, detail='Task not found or inaccessible')" .-> s9
    s1 -->|"TaskDetailService.detail(task_id, limit=limit, children_after_id=children_after_id, dependencies_after_id=dependencies_after_id)"| s10
    s10 -. "self.db.scalar(...)" .-> s11
    s10 -. "select(…).where(…).options(raiseload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...))" .-> s12
    b0["mutation seen.add"]
    s10 -. "mutation seen.add" .-> b0
    b1["mutation ancestors.append"]
    s10 -. "mutation ancestors.append" .-> b1
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
    click s10 "../modules/task_detail_service.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
    class b1 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_detail` | `task_id: int`, `db: DB`, `limit: int`, `children_after_id: int`, `dependencies_after_id: int` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `TaskDetailService.detail` | `task_id`, `limit`, `children_after_id`, `dependencies_after_id` | `Task`, `self.db`, `self.db`, `self.db`, `Task`, `TaskDependency`, `Task`, `self.db` | `response.children`, `response.dependencies`, `response.agent_readiness`, `response.routing_check`, `response.merge_hold`, `response.is_composite` | `None`, `TaskDetailResponse(...)` |
| `self.db.scalar` | - | - | - | - |
| `select(…).where(…).options` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_detail | domain_result | 226 | `domain_result(...)` |
| domain_result | HTTPException | 56 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 56 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 58 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 58 | `str(exc)` |
| domain_result | HTTPException | 60 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 60 | `str(exc)` |
| domain_result | HTTPException | 62 | `HTTPException(404, detail='Task not found or inaccessible')` |
| task_detail | TaskDetailService.detail | 226 | `TaskDetailService(db).detail(task_id, limit=limit, children_after_id=children_after_id, dependencies_after_id=dependencies_after_id)` |
| TaskDetailService.detail | self.db.scalar | 177 | `self.db.scalar(...)` |
| TaskDetailService.detail | select(…).where(…).options | 177 | `select(Task).where(Task.id == task_id).options(raiseload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `seen.add` | `TaskDetailService.detail` | 201 |
| mutation | `ancestors.append` | `TaskDetailService.detail` | 205 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 56 |
| unresolved_call | `domain_result` | `exc.detail` | 56 |
| external_call | `domain_result` | `HTTPException` | 58 |
| external_call | `domain_result` | `HTTPException` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `TaskDetailService.detail` | `self.db.scalar` | 177 |
| unresolved_call | `TaskDetailService.detail` | `select(Task).where(Task.id == task_id).options` | 177 |
| step_limit | `task_detail` | `first 12 steps` | 0 |
| truncated_flow | `task_detail` | `depth limit` | 0 |

## Behavior

This flow starts at `task_detail` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.

References include project/backlog context and current attributed acceptance; their bounded context is not sufficient for agent dispatch.
