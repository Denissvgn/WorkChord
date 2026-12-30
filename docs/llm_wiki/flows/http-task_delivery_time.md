# task_delivery_time

**Entry point:** `task_delivery_time` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [accepted_prerequisites](../modules/accepted_prerequisites.md), [agent_work_service](../modules/agent_work_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), and 13 more

**Complete modules touched:**

- [accepted_prerequisites](../modules/accepted_prerequisites.md)
- [agent_work_service](../modules/agent_work_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [delivery_time_service](../modules/delivery_time_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [query_limits](../modules/query_limits.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)
- [services_delivery_time](../modules/services_delivery_time.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_delivery_time
    participant p1 as DeliveryTimeService.for_task
    participant p2 as domain_result
    participant p3 as DeliveryTimeService
    participant p4 as DeliveryTimeService._times
    participant p5 as stage_times
    participant p6 as DeliveryTimeService._recorded
    participant p7 as pull_request_key
    participant p8 as delivery_evidence
    participant p9 as task_time
    participant p10 as _submissions
    participant p11 as parse_github_url
    participant p12 as _merges
    participant p13 as _preparation
    participant p14 as _reported
    participant p15 as awaiting_merge_approvals
    participant p16 as _reviews
    participant p17 as _pull_facts
    participant p18 as _deployments
    participant p19 as run_entries
    participant p20 as _review
    participant p21 as _waits (backend/app/services/delivery_time_service.py)
    participant p22 as span
    participant p23 as _pull_url
    participant p24 as rated_waits
    participant p25 as current_submissions
    participant p26 as _eligible_verifier
    participant p27 as parse_time
    participant p28 as _work
    participant p29 as HTTPException
    participant p30 as self.db.scalar
    p0->>p1: DeliveryTimeService.for_task
    p0->>p2: domain_result
    p0->>p3: DeliveryTimeService
    p1->>p4: DeliveryTimeService._times
    p1->>p5: stage_times
    p4->>p6: DeliveryTimeService._recorded
    p4->>p7: pull_request_key
    p4->>p8: delivery_evidence
    p4->>p9: task_time
    p8->>p10: _submissions
    p7->>p11: parse_github_url
    p9->>p12: _merges
    p9->>p13: _preparation
    p9->>p14: _reported
    p8->>p15: awaiting_merge_approvals
    p9->>p16: _reviews
    p8->>p17: _pull_facts
    p8->>p18: _deployments
    p9->>p19: run_entries
    p8->>p20: _review
    p9->>p21: _waits (backend/app/services/delivery_time_service.py)
    p9->>p22: span
    p8->>p23: _pull_url
    p9->>p24: rated_waits
    p15->>p25: current_submissions
    p20->>p26: _eligible_verifier
    p12->>p27: parse_time
    p22->>p28: _work
    p2-->>p29: HTTPException(409, detail=exc.detail(...))
    p1-->>p30: self.db.scalar(...)
```

> Call sequence diagram shows 30 of 588 interactions; 558 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 125 (124 omitted); unresolved 1 of 268 (267 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | unresolved | 3 |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 9 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService.for_task` | 16 | - | unresolved | 2 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService.for_task` | 16 | - | external | 3 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService._times` | 21 | [backend/app/services/delivery_time_service.py](../modules/delivery_time_service.md) | internal | 3 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService._times` | 21 | - | unresolved | 22 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService._recorded` | 24 | - | unresolved | 7 |
| `backend/app/services/delivery_time_service.py:DeliveryTimeService._recorded` | 24 | - | external | 2 |
> Omission summary shows 8 of 142 groups; 134 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 196; effect analysis evaluated: 156, partial: 0, unavailable: 40. Counts include steps omitted from the displayed trace.

Collector observations for 156 source steps with known totals: observed: 649, emitted: 649, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_delivery_time` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/task_domain.py:domain_result)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_delivery_time"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str (backend/app/routers/task_domain.py:domain_result)"]
    s11["11. HTTPException"]
    s12["12. str (backend/app/routers/task_domain.py:domain_result)"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str (backend/app/routers/task_domain.py:domain_result)(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_delivery_time` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str (backend/app/routers/task_domain.py:domain_result)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_delivery_time | domain_result | 119 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str (backend/app/routers/task_domain.py:domain_result) | 83 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 73 |
| unresolved_call | `domain_result` | `exc.detail` | 73 |
| external_call | `domain_result` | `HTTPException` | 75 |
| unresolved_call | `domain_result` | `exc.detail` | 75 |
| external_call | `domain_result` | `HTTPException` | 78 |
| unresolved_call | `domain_result` | `exc.detail` | 78 |
| external_call | `domain_result` | `HTTPException` | 81 |
| external_call | `domain_result` | `HTTPException` | 83 |
| step_limit | `task_delivery_time` | `first 12 steps` | 0 |
| truncated_flow | `task_delivery_time` | `depth limit` | 0 |

## Behavior

This flow starts at `task_delivery_time` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
