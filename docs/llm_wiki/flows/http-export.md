# export

**Entry point:** `export` (`http`)
**Source:** [time_entries](../modules/time_entries.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [query_limits](../modules/query_limits.md), [routers_task_domain](../modules/routers_task_domain.md), [time_entries](../modules/time_entries.md), and 1 more

**Complete modules touched:**

- [app_authority](../modules/app_authority.md)
- [query_limits](../modules/query_limits.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [time_entries](../modules/time_entries.md)
- [time_report_service](../modules/time_report_service.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as export
    participant p1 as TimeReportService.export
    participant p2 as domain_result
    participant p3 as TimeReportService
    participant p4 as TimeReportService.statement
    participant p5 as internal_authority
    participant p6 as CollectionLimitExceededError
    participant p7 as TimeReportService.item
    participant p8 as AuthorityError
    participant p9 as TimeReportService.csv
    participant p10 as Response
    participant p11 as exc.detail
    participant p12 as HTTPException
    participant p13 as ValueError (backend/app/services/time…y:TimeReportService.export)
    participant p14 as (…).all (backend/app/services/time…y:TimeReportService.export)
    participant p15 as self.db.execute
    participant p16 as query.order_by(…).limit
    participant p17 as query.order_by
    participant p18 as str
    participant p19 as len
    participant p20 as values.append
    participant p21 as self.ledger.principal_id (backend/app/services/time…y:TimeReportService.export)
    p0->>p1: TimeReportService.export
    p0->>p2: domain_result
    p0->>p3: TimeReportService
    p1->>p4: TimeReportService.statement
    p1->>p5: internal_authority
    p1->>p6: CollectionLimitExceededError
    p1->>p7: TimeReportService.item
    p1->>p8: AuthorityError
    p1->>p9: TimeReportService.csv
    p0-->>p10: Response(content=content, media_type='text/csv', headers={...})
    p2-->>p11: exc.detail
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p1-->>p13: ValueError (backend/app/services/time…y:TimeReportService.export)('Choose totals or your personal entries')
    p2-->>p12: HTTPException(409, detail=exc.detail(...))
    p2-->>p11: exc.detail
    p1-->>p14: (…).all (backend/app/services/time…y:TimeReportService.export)
    p2-->>p12: HTTPException(422, detail=exc.detail(...))
    p1-->>p15: self.db.execute(...)
    p2-->>p11: exc.detail
    p1-->>p16: query.order_by(…).limit(5001)
    p2-->>p12: HTTPException(404, detail=str(...))
    p1-->>p17: query.order_by('task_id')
    p2-->>p18: str(exc)
    p1-->>p19: len(rows)
    p2-->>p12: HTTPException(422, detail=[...])
    p2-->>p18: str(exc)
    p2-->>p12: HTTPException(404, detail='Task not found or inaccessible')
    p1-->>p20: values.append([...])
    p1-->>p20: values.append([...])
    p1-->>p21: self.ledger.principal_id (backend/app/services/time…y:TimeReportService.export)
```

> Call sequence diagram shows 30 of 98 interactions; 68 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 34 (23 omitted); unresolved 10 of 52 (42 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/time_report_service.py:TimeReportService.statement` | 16 | - | unresolved | 32 |
| `backend/app/services/time_report_service.py:TimeReportService.statement` | 16 | - | external | 19 |
| `backend/app/services/time_report_service.py:TimeReportService.statement` | 16 | [backend/app/authority.py](../modules/app_authority.md) | internal | 2 |
| `backend/app/authority.py:internal_authority` | 64 | - | unresolved | 1 |
| `backend/app/services/time_report_service.py:TimeReportService.export` | 14 | - | unresolved | 6 |
| `backend/app/services/time_report_service.py:TimeReportService.export` | 14 | - | external | 2 |
| `backend/app/services/time_report_service.py:TimeReportService.export` | 14 | [backend/app/query_limits.py](../modules/query_limits.md) | internal | 1 |
| `backend/app/services/time_report_service.py:TimeReportService.csv` | 92 | - | external | 2 |
> Omission summary shows 8 of 9 groups; 1 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 13; effect analysis evaluated: 8, partial: 0, unavailable: 5. Counts include steps omitted from the displayed trace.

Collector observations for 8 source steps with known totals: observed: 44, emitted: 44, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `export` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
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
    s1["1. export"]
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
    click s1 "../modules/time_entries.md"
    click s2 "../modules/routers_task_domain.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `export` | `db: DB`, `project_id: int`, `start: date`, `end: date`, `scope: Literal['mine', 'project']`, `kind: Literal['totals', 'entries']` | - | - | `Response(...)` |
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
| export | domain_result | 60 | `domain_result(...)` |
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
| step_limit | `export` | `first 12 steps` | 0 |

## Behavior

This flow starts at `export` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
