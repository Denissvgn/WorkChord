# review_task

**Entry point:** `review_task` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [agent_readiness](../modules/agent_readiness.md), [commands](../modules/commands.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), and 14 more

**Complete modules touched:**

- [agent_readiness](../modules/agent_readiness.md)
- [commands](../modules/commands.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [merge_approval](../modules/merge_approval.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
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
    participant p0 as review_task
    participant p1 as TaskService.task_to_response
    participant p2 as receipt
    participant p3 as domain_result
    participant p4 as TaskBriefService
    participant p5 as TaskService
    participant p6 as stale_reasons
    participant p7 as merge_hold
    participant p8 as task_signals
    participant p9 as evaluate_agent_readiness
    participant p10 as ExternalLinkService.task_links_to_response
    participant p11 as working_today
    participant p12 as ExternalLinkService.link_to_response
    participant p13 as ExternalLinkService.legacy_task_link_response
    participant p14 as GitHubReconciliationService._pull_links
    participant p15 as task_context
    participant p16 as current_submission
    participant p17 as _hold
    participant p18 as _add_criterion
    participant p19 as brief_definition_blockers
    participant p20 as current_link_observation
    participant p21 as ExternalLinkService.iter_task_pull_links
    participant p22 as _sha (backend/app/services/delivery_merge_gate.py)
    participant p23 as _sha (backend/app/services/gith…reconciliation_service.py)
    participant p24 as pull_request_key
    participant p25 as current_command
    participant p26 as AgentMergeApprovalReceipt
    participant p27 as TaskAssignee
    participant p28 as TaskProject
    participant p29 as HTTPException (backend/app/routers/task_domain.py:review_task)
    participant p30 as TaskBriefService(…).review_or_hold
    p0->>p1: TaskService.task_to_response
    p0->>p2: receipt
    p0->>p3: domain_result
    p0->>p4: TaskBriefService
    p0->>p5: TaskService
    p2->>p6: stale_reasons
    p2->>p7: merge_hold
    p1->>p8: task_signals
    p1->>p9: evaluate_agent_readiness
    p1->>p10: ExternalLinkService.task_links_to_response
    p8->>p11: working_today
    p10->>p12: ExternalLinkService.link_to_response
    p10->>p13: ExternalLinkService.legacy_task_link_response
    p7->>p14: GitHubReconciliationService._pull_links
    p6->>p15: task_context
    p6->>p16: current_submission
    p7->>p17: _hold
    p9->>p18: _add_criterion
    p9->>p19: brief_definition_blockers
    p12->>p20: current_link_observation
    p14->>p21: ExternalLinkService.iter_task_pull_links
    p16->>p22: _sha (backend/app/services/delivery_merge_gate.py)
    p22->>p23: _sha (backend/app/services/gith…reconciliation_service.py)
    p20->>p24: pull_request_key
    p1->>p25: current_command
    p2->>p26: AgentMergeApprovalReceipt
    p1->>p27: TaskAssignee
    p1->>p28: TaskProject
    p0-->>p29: HTTPException (backend/app/routers/task_domain.py:review_task)(404, detail='Task not found or inaccessible')
    p0-->>p30: TaskBriefService(…).review_or_hold(task_id, data)
```

> Call sequence diagram shows 30 of 273 interactions; 243 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 85 (84 omitted); unresolved 1 of 109 (108 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 10 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/commands.py:current_command` | 20 | - | external | 2 |
| `backend/app/commands.py:current_command` | 20 | - | unresolved | 1 |
| `backend/app/services/task_service.py:TaskService.task_to_response` | 19 | - | unresolved | 10 |
| `backend/app/services/task_service.py:TaskService.task_to_response` | 19 | - | external | 7 |
| `backend/app/services/work_metrics.py:working_today` | 29 | - | unresolved | 2 |
| `backend/app/services/work_metrics.py:working_today` | 29 | [backend/app/utils/time.py](../modules/time.md) | internal | 2 |
> Omission summary shows 8 of 77 groups; 69 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 80; effect analysis evaluated: 64, partial: 0, unavailable: 16. Counts include steps omitted from the displayed trace.

Collector observations for 64 source steps with known totals: observed: 394, emitted: 394, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `review_task` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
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
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. review_task"]
    s2["2. domain_result"]
    s3["3. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s4["4. exc.detail"]
    s5["5. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s6["6. exc.detail"]
    s7["7. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s8["8. exc.detail"]
    s9["9. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException (backend/app/routers/task_domain.py:domain_result)"]
    s12["12. str (backend/app/routers/task_domain.py:domain_result)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(422, detail=[...])" .-> s9
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s10
    s2 -. "HTTPException (backend/app/routers/task_domain.py:domain_result)(404, detail=str(...))" .-> s11
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `review_task` | `task_id: int`, `data: TaskReviewWrite`, `db: DB` | - | `response.merge_approval`, `response.merge_hold` | `response` |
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
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| review_task | domain_result | 321 | `domain_result(...)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 79 | `str(exc)` |
| domain_result | HTTPException (backend/app/routers/task_domain.py:domain_result) | 81 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 81 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 71 |
| unresolved_call | `domain_result` | `exc.detail` | 71 |
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 76 |
| unresolved_call | `domain_result` | `exc.detail` | 76 |
| external_call | `domain_result` | `HTTPException` | 79 |
| external_call | `domain_result` | `HTTPException` | 81 |
| step_limit | `review_task` | `first 12 steps` | 0 |
| truncated_flow | `review_task` | `depth limit` | 0 |

## Behavior

This flow starts at `review_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
