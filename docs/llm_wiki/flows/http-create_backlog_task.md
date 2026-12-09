# create_backlog_task

**Entry point:** `create_backlog_task` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [commands](../modules/commands.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), and 7 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [commands](../modules/commands.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_external_link](../modules/schemas_external_link.md)
- [schemas_task](../modules/schemas_task.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_backlog_task
    participant p1 as TaskService.task_to_response
    participant p2 as domain_result
    participant p3 as TaskService
    participant p4 as task_signals
    participant p5 as evaluate_agent_readiness
    participant p6 as ExternalLinkService.task_links_to_response
    participant p7 as working_today
    participant p8 as ExternalLinkService.link_to_response
    participant p9 as ExternalLinkService.legacy_task_link_response
    participant p10 as _add_criterion
    participant p11 as brief_definition_blockers
    participant p12 as current_link_observation
    participant p13 as pull_request_key
    participant p14 as current_command
    participant p15 as TaskAssignee
    participant p16 as TaskProject
    participant p17 as TaskMilestone
    participant p18 as TaskClaimedBy
    participant p19 as tolerant_brief_for_read
    participant p20 as TaskResponse
    participant p21 as ExternalLinkService
    participant p22 as utc_now
    participant p23 as effective_work_flags
    participant p24 as _dependency_task
    participant p25 as postponed_work_under
    participant p26 as as_utc
    participant p27 as _description_is_actionable
    participant p28 as TaskAgentReadiness
    participant p29 as HTTPException (backend/app/routers/task_…in.py:create_backlog_task)
    participant p30 as TaskService(…).create
    p0->>p1: TaskService.task_to_response
    p0->>p2: domain_result
    p0->>p3: TaskService
    p1->>p4: task_signals
    p1->>p5: evaluate_agent_readiness
    p1->>p6: ExternalLinkService.task_links_to_response
    p4->>p7: working_today
    p6->>p8: ExternalLinkService.link_to_response
    p6->>p9: ExternalLinkService.legacy_task_link_response
    p5->>p10: _add_criterion
    p5->>p11: brief_definition_blockers
    p8->>p12: current_link_observation
    p12->>p13: pull_request_key
    p1->>p14: current_command
    p1->>p15: TaskAssignee
    p1->>p16: TaskProject
    p1->>p17: TaskMilestone
    p1->>p18: TaskClaimedBy
    p1->>p19: tolerant_brief_for_read
    p1->>p20: TaskResponse
    p1->>p21: ExternalLinkService
    p5->>p22: utc_now
    p4->>p23: effective_work_flags
    p5->>p24: _dependency_task
    p5->>p25: postponed_work_under
    p5->>p26: as_utc
    p5->>p27: _description_is_actionable
    p5->>p28: TaskAgentReadiness
    p0-->>p29: HTTPException (backend/app/routers/task_…in.py:create_backlog_task)(422, detail=[...])
    p0-->>p30: TaskService(…).create(None, data.model_copy(...))
```

> Call sequence diagram shows 30 of 180 interactions; 150 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 59 (58 omitted); unresolved 1 of 73 (72 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 3 | - | external | 10 |
| `backend/app/routers/task_domain.py:domain_result` | 3 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:create_backlog_task` | 1 | - | unresolved | 1 |
| `backend/app/commands.py:current_command` | 21 | - | external | 2 |
| `backend/app/commands.py:current_command` | 21 | - | unresolved | 1 |
| `backend/app/services/task_service.py:TaskService.task_to_response` | 20 | - | unresolved | 10 |
| `backend/app/services/task_service.py:TaskService.task_to_response` | 20 | - | external | 7 |
| `backend/app/services/work_metrics.py:working_today` | 30 | - | unresolved | 2 |
> Omission summary shows 8 of 45 groups; 37 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 49; effect analysis evaluated: 36, partial: 0, unavailable: 13. Counts include steps omitted from the displayed trace.

Collector observations for 36 source steps with known totals: observed: 222, emitted: 222, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_backlog_task` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `HTTPException (backend/app/routers/task_…in.py:create_backlog_task)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_backlog_task"]
    s2["2. HTTPException (backend/app/routers/task_…in.py:create_backlog_task)"]
    s3["3. domain_result"]
    s4["4. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s5["5. exc.detail"]
    s6["6. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s7["7. exc.detail"]
    s8["8. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s9["9. exc.detail"]
    s10["10. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. str (backend/app/routers/task_domain.py:domain_result)"]
    s12["12. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s1 -. "HTTPException (backend/app/routers/task_…in.py:create_backlog_task)(422, detail=[...])" .-> s2
    s1 -->|"domain_result(...)"| s3
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s6
    s3 -. "exc.detail(data not statically known)" .-> s7
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=exc.detail(...))" .-> s8
    s3 -. "exc.detail(data not statically known)" .-> s9
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=[...])" .-> s10
    s3 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s11
    s3 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(404, detail=str(...))" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s3 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_backlog_task` | `project_id: int`, `data: TaskCreate`, `db: DB` | - | - | `...` |
| `HTTPException (backend/app/routers/task_…in.py:create_backlog_task)` | - | - | - | - |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_backlog_task | HTTPException (backend/app/routers/task_…in.py:create_backlog_task) | 256 | `HTTPException(422, detail=[...])` |
| create_backlog_task | domain_result | 257 | `domain_result(...)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 79 | `str(exc)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 81 | `HTTPException(404, detail=str(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `create_backlog_task` | `HTTPException` | 256 |
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `create_backlog_task` | `first 12 steps` | 0 |
| truncated_flow | `create_backlog_task` | `depth limit` | 0 |

## Behavior

This flow starts at `create_backlog_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
