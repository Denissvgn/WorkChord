# personal_notification_deliveries

**Entry point:** `personal_notification_deliveries` (`http`)
**Source:** [routers_discussion](../modules/routers_discussion.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [discussion_service](../modules/discussion_service.md), [routers_discussion](../modules/routers_discussion.md), [routers_task_domain](../modules/routers_task_domain.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as personal_notification_deliveries
    participant p1 as DiscussionService.delivery_status
    participant p2 as domain_result
    participant p3 as DiscussionService
    participant p4 as DiscussionService.principal_id
    participant p5 as AuthorityError
    participant p6 as HTTPException
    participant p7 as exc.detail
    participant p8 as ValueError
    participant p9 as select(…).join(…).where
    participant p10 as select(…).join
    participant p11 as select
    participant p12 as OutboundWebhookDelivery.payload_json[…].as_integer (backend/app/services/disc…Service.delivery_status, 1)
    participant p13 as OutboundWebhookDelivery.payload_json[…].as_integer (backend/app/services/disc…ionService.delivery_status)
    participant p14 as str
    participant p15 as (…).all
    participant p16 as self.db.execute
    participant p17 as query.order_by(…).limit
    participant p18 as query.order_by
    participant p19 as len
    p0->>p1: DiscussionService.delivery_status
    p0->>p2: domain_result
    p0->>p3: DiscussionService
    p1->>p4: DiscussionService.principal_id
    p4->>p5: AuthorityError
    p2-->>p6: HTTPException(409, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p1-->>p8: ValueError('Use a bounded delivery cursor')
    p2-->>p6: HTTPException(409, detail=exc.detail(...))
    p1-->>p9: select(…).join(…).where(..., ..., ...)
    p2-->>p7: exc.detail
    p1-->>p10: select(…).join(Task, ...)
    p2-->>p6: HTTPException(422, detail=exc.detail(...))
    p1-->>p11: select(OutboundWebhookDelivery, Task.title)
    p2-->>p7: exc.detail
    p1-->>p12: OutboundWebhookDelivery.payload_json[…].as_integer (backend/app/services/disc…Service.delivery_status, 1)
    p2-->>p6: HTTPException(422, detail=[...])
    p1-->>p13: OutboundWebhookDelivery.payload_json[…].as_integer (backend/app/services/disc…ionService.delivery_status)
    p2-->>p14: str(exc)
    p1-->>p15: (…).all
    p2-->>p6: HTTPException(404, detail=str(...))
    p1-->>p16: self.db.execute(...)
    p2-->>p14: str(exc)
    p1-->>p17: query.order_by(…).limit(...)
    p2-->>p6: HTTPException(422, detail=[...])
    p1-->>p18: query.order_by(OutboundWebhookDelivery.id)
    p2-->>p14: str(exc)
    p1-->>p19: len(rows)
    p2-->>p6: HTTPException(404, detail='Task not found or inaccessible')
    p1-->>p19: len(rows)
```

> Call sequence diagram shows 30 of 31 interactions; 1 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 14 of 14 (0 omitted); unresolved 11 of 12 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/discussion_service.py:DiscussionService.principal_id` | 17 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 4, partial: 0, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 16, emitted: 16, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `personal_notification_deliveries` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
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
    s1["1. personal_notification_deliveries"]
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
    click s1 "../modules/routers_discussion.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `personal_notification_deliveries` | `db: DiscussionDatabase`, `after_id: int`, `limit: int` | - | - | `...` |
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
| personal_notification_deliveries | domain_result | 80 | `domain_result(...)` |
| domain_result | HTTPException | 71 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 71 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 73 | `HTTPException(409, detail=exc.detail(...))` |
| domain_result | exc.detail | 73 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 76 | `HTTPException(422, detail=exc.detail(...))` |
| domain_result | exc.detail | 76 | `exc.detail(data not statically known)` |
| domain_result | HTTPException | 79 | `HTTPException(422, detail=[...])` |
| domain_result | str | 79 | `str(exc)` |
| domain_result | HTTPException | 81 | `HTTPException(404, detail=str(...))` |
| domain_result | str | 81 | `str(exc)` |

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
| step_limit | `personal_notification_deliveries` | `first 12 steps` | 0 |

## Behavior

Shows the current person’s scoped inbox delivery state and bounded attempt information. Access/subscription suppression is distinct from successful delivery and transient failure; private transport payloads are not returned.
