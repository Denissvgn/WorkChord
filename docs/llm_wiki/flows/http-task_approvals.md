# task_approvals

**Entry point:** `task_approvals` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [config](../modules/config.md), [routers_task_domain](../modules/routers_task_domain.md), [task_acceptance](../modules/task_acceptance.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [config](../modules/config.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_acceptance](../modules/task_acceptance.md)
- [task_approval_service](../modules/task_approval_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as task_approvals
    participant p1 as TaskApprovalService.read
    participant p2 as domain_result
    participant p3 as TaskApprovalService
    participant p4 as require_project
    participant p5 as approvals_for
    participant p6 as unmet_approval_gates
    participant p7 as get_settings
    participant p8 as unmet_gates
    participant p9 as acceptance_exists
    participant p10 as qualifying_acceptance
    participant p11 as approval_gate
    participant p12 as _readable
    participant p13 as AuthorityError
    participant p14 as record_response
    participant p15 as Settings
    participant p16 as internal_authority
    participant p17 as current_acceptance
    participant p18 as _independent_verdict
    participant p19 as _accepted_episode
    participant p20 as HTTPException
    participant p21 as self.db.scalar
    participant p22 as exc.detail
    participant p23 as select(…).where (backend/app/services/task…y:TaskApprovalService.read)
    participant p24 as select (backend/app/services/task…y:TaskApprovalService.read)
    participant p25 as LookupError
    p0->>p1: TaskApprovalService.read
    p0->>p2: domain_result
    p0->>p3: TaskApprovalService
    p1->>p4: require_project
    p1->>p5: approvals_for
    p1->>p6: unmet_approval_gates
    p4->>p7: get_settings
    p6->>p8: unmet_gates
    p8->>p9: acceptance_exists
    p9->>p10: qualifying_acceptance
    p1->>p11: approval_gate
    p6->>p12: _readable
    p4->>p13: AuthorityError
    p5->>p14: record_response
    p7->>p15: Settings
    p8->>p16: internal_authority
    p9->>p17: current_acceptance
    p10->>p18: _independent_verdict
    p10->>p19: _accepted_episode
    p2-->>p20: HTTPException(409, detail=exc.detail(...))
    p1-->>p21: self.db.scalar(...)
    p2-->>p22: exc.detail
    p1-->>p23: select(…).where (backend/app/services/task…y:TaskApprovalService.read)(...)
    p2-->>p20: HTTPException(409, detail=exc.detail(...))
    p1-->>p24: select (backend/app/services/task…y:TaskApprovalService.read)(Task)
    p2-->>p22: exc.detail
    p1-->>p25: LookupError('Task not found or inaccessible')
    p2-->>p20: HTTPException(422, detail=exc.detail(...))
    p2-->>p22: exc.detail
    p2-->>p20: HTTPException(422, detail=[...])
```

> Call sequence diagram shows 30 of 94 interactions; 64 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 6 of 31 (25 omitted); unresolved 5 of 42 (37 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/task_domain.py:domain_result` | 2 | - | external | 6 |
| `backend/app/authority.py:require_project` | 21 | - | unresolved | 3 |
| `backend/app/authority.py:require_project` | 21 | [backend/app/authority.py](../modules/app_authority.md) | internal | 1 |
| `backend/app/services/task_approval_service.py:approval_gate` | 29 | - | external | 3 |
| `backend/app/services/task_approval_service.py:approval_gate` | 29 | - | unresolved | 1 |
| `backend/app/services/task_approval_service.py:approvals_for` | 34 | - | unresolved | 6 |
| `backend/app/services/task_approval_service.py:approvals_for` | 34 | - | external | 1 |
| `backend/app/services/task_approval_service.py:_readable` | 44 | - | unresolved | 2 |
> Omission summary shows 8 of 18 groups; 10 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

> Trace truncated at the depth limit; deeper calls are omitted.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 22; effect analysis evaluated: 19, partial: 0, unavailable: 3. Counts include steps omitted from the displayed trace.

Collector observations for 19 source steps with known totals: observed: 68, emitted: 68, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `task_approvals` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. task_approvals"]
    s2["2. domain_result"]
    s3["3. HTTPException"]
    s4["4. exc.detail"]
    s5["5. HTTPException"]
    s6["6. exc.detail"]
    s7["7. HTTPException"]
    s8["8. exc.detail"]
    s9["9. HTTPException"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. str"]
    s1 -->|"domain_result(...)"| s2
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s3
    s2 -. "exc.detail(data not statically known)" .-> s4
    s2 -. "HTTPException(409, detail=exc.detail(...))" .-> s5
    s2 -. "exc.detail(data not statically known)" .-> s6
    s2 -. "HTTPException(422, detail=exc.detail(...))" .-> s7
    s2 -. "exc.detail(data not statically known)" .-> s8
    s2 -. "HTTPException(422, detail=[...])" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(404, detail=str(...))" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `task_approvals` | `task_id: int`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused`, `NotFoundError` | - | `result` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| task_approvals | domain_result | 485 | `domain_result(...)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 75 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 75 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 78 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 78 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 81 | `HTTPException(422, detail=[...])` |
| domain_result | str | 81 | `str(exc)` |
| domain_result | HTTPException | 83 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 83 | `str(exc)` |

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
| step_limit | `task_approvals` | `first 12 steps` | 0 |
| truncated_flow | `task_approvals` | `depth limit` | 0 |

## Behavior

`GET /tasks/{task_id}/approvals`. Returns the approvals recorded on the task, newest first (at most 50), and whether its brief sets `owner_approval_gate`, which keeps dependent work from starting until an approval is recorded.
