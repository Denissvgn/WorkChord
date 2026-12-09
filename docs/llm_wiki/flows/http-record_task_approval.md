# record_task_approval

**Entry point:** `record_task_approval` (`http`)
**Source:** [routers_task_domain](../modules/routers_task_domain.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_task_approval](../modules/models_task_approval.md), [routers_task_domain](../modules/routers_task_domain.md), and 2 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_task_approval](../modules/models_task_approval.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_approval_service](../modules/task_approval_service.md)
- [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as record_task_approval
    participant p1 as TaskApprovalService.record
    participant p2 as domain_result
    participant p3 as TaskApprovalService
    participant p4 as require_approval_recorder
    participant p5 as TaskApprovalService._record
    participant p6 as TaskApprovalService._recorder
    participant p7 as AuthorityError
    participant p8 as PlanningConflict
    participant p9 as utc_now
    participant p10 as internal_authority
    participant p11 as TaskApproval
    participant p12 as approval_gate
    participant p13 as record_response
    participant p14 as HTTPException
    participant p15 as self.db.scalar (backend/app/services/task…TaskApprovalService.record)
    participant p16 as exc.detail
    participant p17 as select(…).where (backend/app/services/task…TaskApprovalService.record)
    participant p18 as select (backend/app/services/task…TaskApprovalService.record)
    participant p19 as LookupError (backend/app/services/task…TaskApprovalService.record)
    participant p20 as authority.reason.strip
    participant p21 as str
    participant p22 as replace
    p0->>p1: TaskApprovalService.record
    p0->>p2: domain_result
    p0->>p3: TaskApprovalService
    p1->>p4: require_approval_recorder
    p1->>p5: TaskApprovalService._record
    p5->>p6: TaskApprovalService._recorder
    p1->>p7: AuthorityError
    p5->>p8: PlanningConflict
    p5->>p9: utc_now
    p5->>p10: internal_authority
    p5->>p11: TaskApproval
    p5->>p12: approval_gate
    p5->>p13: record_response
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p1-->>p15: self.db.scalar (backend/app/services/task…TaskApprovalService.record)(...)
    p2-->>p16: exc.detail
    p1-->>p17: select(…).where (backend/app/services/task…TaskApprovalService.record)(...)
    p2-->>p14: HTTPException(409, detail=exc.detail(...))
    p1-->>p18: select (backend/app/services/task…TaskApprovalService.record)(Task)
    p2-->>p16: exc.detail
    p1-->>p19: LookupError (backend/app/services/task…TaskApprovalService.record)('Task not found or inaccessible')
    p2-->>p14: HTTPException(422, detail=exc.detail(...))
    p2-->>p16: exc.detail
    p1-->>p20: authority.reason.strip
    p2-->>p14: HTTPException(404, detail=str(...))
    p2-->>p21: str(exc)
    p1-->>p22: replace(authority, reason=...)
    p2-->>p14: HTTPException(422, detail=[...])
    p2-->>p21: str(exc)
    p2-->>p14: HTTPException(404, detail='Task not found or inaccessible')
```

> Call sequence diagram shows 30 of 69 interactions; 39 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 24 (13 omitted); unresolved 6 of 26 (20 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/task_approval_service.py:require_approval_recorder` | 19 | - | unresolved | 2 |
| `backend/app/services/task_approval_service.py:require_approval_recorder` | 19 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/services/task_approval_service.py:TaskApprovalService._record` | 27 | - | unresolved | 12 |
| `backend/app/services/task_approval_service.py:TaskApprovalService._record` | 27 | - | external | 7 |
| `backend/app/services/task_approval_service.py:TaskApprovalService._record` | 27 | [backend/app/services/task_approval_service.py](../modules/task_approval_service.md) | internal | 1 |
| `backend/app/services/task_approval_service.py:TaskApprovalService._record` | 27 | [backend/app/commands.py](../modules/commands.md) | internal | 2 |
| `backend/app/utils/time.py:utc_now` | 35 | - | external | 1 |
| `backend/app/authority.py:internal_authority` | 44 | - | unresolved | 1 |
> Omission summary shows 8 of 13 groups; 5 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 20; effect analysis evaluated: 12, partial: 0, unavailable: 8. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 58, emitted: 58, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `record_task_approval` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `domain_result` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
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
    s1["1. record_task_approval"]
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
    s2 -. "HTTPException(404, detail=str(...))" .-> s9
    s2 -. "str(exc)" .-> s10
    s2 -. "HTTPException(422, detail=[...])" .-> s11
    s2 -. "str(exc)" .-> s12
    click s1 "../modules/routers_task_domain.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `record_task_approval` | `task_id: int`, `data: TaskApprovalWrite`, `db: DB` | - | - | `...` |
| `domain_result` | `awaitable` | `TaskVersionConflictError`, `PrerequisitesNotClosed`, `ReviewRefused` | - | `result` |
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
| record_task_approval | domain_result | 463 | `domain_result(...)` |
| domain_result | HTTPException | 60 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 60 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 62 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 62 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 65 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 65 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 67 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 67 | `str(exc)` |
| domain_result | HTTPException | 69 | `HTTPException(422, detail=[...])` |
| domain_result | str | 69 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `domain_result` | `HTTPException` | 60 |
| unresolved_call | `domain_result` | `exc.detail` | 60 |
| external_call | `domain_result` | `HTTPException` | 62 |
| unresolved_call | `domain_result` | `exc.detail` | 62 |
| external_call | `domain_result` | `HTTPException` | 65 |
| unresolved_call | `domain_result` | `exc.detail` | 65 |
| external_call | `domain_result` | `HTTPException` | 67 |
| external_call | `domain_result` | `HTTPException` | 69 |
| step_limit | `record_task_approval` | `first 12 steps` | 0 |

## Behavior

`POST /tasks/{task_id}/approvals`. Records an owner's approval of one task, given elsewhere, on the owner's instruction and with a reason. Only a workspace operator or the project's PM agent may record it; worker, verifier and read-only authorities are refused, as is a summary task. The record is advisory: it never changes the task's status, progress or acceptance and does not count as an independent review. The reason is carried into the command audit.
