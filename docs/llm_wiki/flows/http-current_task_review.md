# current_task_review

**Entry point:** `current_task_review` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [authority](../modules/authority.md), [commands](../modules/commands.md), [config](../modules/config.md), and 16 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [authority](../modules/authority.md)
- [commands](../modules/commands.md)
- [config](../modules/config.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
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
- [task_review_projection](../modules/task_review_projection.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as current_task_review
    participant p1 as TaskDetailService.detail
    participant p2 as current_verdict
    participant p3 as domain_result
    participant p4 as TaskDetailService
    participant p5 as require_project
    participant p6 as TaskService.load_owner_names
    participant p7 as TaskService.task_to_response
    participant p8 as TaskDetailService._policy_flags
    participant p9 as TaskDetailService.page
    participant p10 as TaskDetailService.references
    participant p11 as postponement_record
    participant p12 as get_settings
    participant p13 as displayed_state_expression
    participant p14 as task_signals
    participant p15 as acceptance_exists
    participant p16 as evaluate_agent_readiness
    participant p17 as ExternalLinkService.task_links_to_response
    participant p18 as working_today
    participant p19 as ExternalLinkService.link_to_response
    participant p20 as ExternalLinkService.legacy_task_link_response
    participant p21 as qualifying_acceptance
    participant p22 as _add_criterion
    participant p23 as current_link_observation
    participant p24 as _independent_verdict
    participant p25 as TaskService
    participant p26 as TaskAgentReadiness
    participant p27 as PlanningConflict
    participant p28 as TaskDetailService.reviewer_names
    participant p29 as HTTPException
    participant p30 as self.db.scalar
    p0->>p1: TaskDetailService.detail
    p0->>p2: current_verdict
    p0->>p3: domain_result
    p0->>p4: TaskDetailService
    p1->>p5: require_project
    p1->>p6: TaskService.load_owner_names
    p1->>p7: TaskService.task_to_response
    p1->>p8: TaskDetailService._policy_flags
    p1->>p9: TaskDetailService.page
    p1->>p10: TaskDetailService.references
    p1->>p11: postponement_record
    p5->>p12: get_settings
    p10->>p13: displayed_state_expression
    p7->>p14: task_signals
    p10->>p15: acceptance_exists
    p7->>p16: evaluate_agent_readiness
    p7->>p17: ExternalLinkService.task_links_to_response
    p14->>p18: working_today
    p17->>p19: ExternalLinkService.link_to_response
    p17->>p20: ExternalLinkService.legacy_task_link_response
    p15->>p21: qualifying_acceptance
    p16->>p22: _add_criterion
    p19->>p23: current_link_observation
    p21->>p24: _independent_verdict
    p1->>p25: TaskService
    p1->>p26: TaskAgentReadiness
    p1->>p27: PlanningConflict
    p1->>p28: TaskDetailService.reviewer_names
    p3-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar(...)
```

> Call sequence diagram shows 30 of 336 interactions; 306 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 100 (99 omitted); unresolved 1 of 151 (150 omitted). These counts cover the captured static trace.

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
> Omission summary shows 8 of 87 groups; 79 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 86; effect analysis evaluated: 65, partial: 0, unavailable: 21. Counts include steps omitted from the displayed trace.

Collector observations for 65 source steps with known totals: observed: 334, emitted: 334, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `current_task_review` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `TaskDetailService.detail` | `available` | `evaluated` | `available` | `19` | `19` | `0` |
| `self.db.scalar` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `select(…).where(…).options` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. current_task_review"]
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
    s1 -->|"TaskDetailService.detail(task_id, limit=1)"| s10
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
| `current_task_review` | `task_id: int`, `db: DB` | - | - | `{...}` |
| `domain_result` | `awaitable` | `TaskVersionConflictError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `TaskDetailService.detail` | `task_id`, `limit`, `children_after_id`, `dependencies_after_id` | `Task`, `self.db`, `Task`, `TaskDependency`, `Task`, `self.db`, `self.db` | `response.children`, `response.dependencies`, `response.agent_readiness`, `response.is_composite` | `None`, `TaskDetailResponse(...)` |
| `self.db.scalar` | - | - | - | - |
| `select(…).where(…).options` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| current_task_review | domain_result | 302 | `domain_result(...)` |
| domain_result | HTTPException | 56 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 56 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 58 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 58 | `str(exc)` |
| domain_result | HTTPException | 60 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 60 | `str(exc)` |
| domain_result | HTTPException | 62 | `HTTPException(404, detail='Task not found or inaccessible')` |
| current_task_review | TaskDetailService.detail | 302 | `TaskDetailService(db).detail(task_id, limit=1)` |
| TaskDetailService.detail | self.db.scalar | 177 | `self.db.scalar(...)` |
| TaskDetailService.detail | select(…).where(…).options | 177 | `select(Task).where(Task.id == task_id).options(raiseload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...), selectinload(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `seen.add` | `TaskDetailService.detail` | 196 |
| mutation | `ancestors.append` | `TaskDetailService.detail` | 200 |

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
| step_limit | `current_task_review` | `first 12 steps` | 0 |
| truncated_flow | `current_task_review` | `depth limit` | 0 |

## Behavior

Checks current task visibility through the bounded detail service, then selects the latest review matching the current task, brief and artifact revisions. The response includes the task version with the verdict or null. This lookup does not depend on the first history page and does not mutate task state.

A rejection describes the current work only while the task, brief and artifact revisions match. A retained closure keeps its history. Its visible acceptance requires a qualifying verdict for the current accepted episode. For independent review, a recorded contributor to the same manual execution episode remains a contributor through handoff.
