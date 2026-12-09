# get_my_agent_work

**Entry point:** `get_my_agent_work` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md), [time](../modules/time.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_my_agent_work
    participant p1 as _handle_agent_error
    participant p2 as _if_none_match_matches
    participant p3 as utc_now
    participant p4 as _if_none_match_matches.<locals>.normalize
    participant p5 as is_plain_lookup_error
    participant p6 as max
    participant p7 as service.get_work
    participant p8 as service.work_etag
    participant p9 as int
    participant p10 as (…).total_seconds
    participant p11 as str (backend/app/routers/agent.py:get_my_agent_work)
    participant p12 as Response
    participant p13 as response.headers.update
    participant p14 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p15 as datetime.now
    participant p16 as any
    participant p17 as exc.detail
    participant p18 as candidate.strip
    participant p19 as getattr
    participant p20 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p21 as value.split
    participant p22 as HTTPException
    p0->>p1: _handle_agent_error
    p0->>p2: _if_none_match_matches
    p0->>p3: utc_now
    p2->>p4: _if_none_match_matches.<locals>.normalize
    p1->>p5: is_plain_lookup_error
    p0-->>p6: max(1, int(...))
    p0-->>p7: service.get_work(actor, limit=limit, cursor=cursor)
    p0-->>p8: service.work_etag(decision, cursor=cursor, limit=limit)
    p0-->>p9: int(...)
    p0-->>p10: (…).total_seconds
    p0-->>p11: str (backend/app/routers/agent.py:get_my_agent_work)(retry_after)
    p0-->>p12: Response(status_code=status.HTTP_304_NOT_MODIFIED, headers=cache_headers)
    p0-->>p13: response.headers.update(cache_headers)
    p1-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p3-->>p15: datetime.now(UTC)
    p1-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p16: any(...)
    p1-->>p17: exc.detail
    p2-->>p18: candidate.strip
    p1-->>p19: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p20: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p21: value.split(',')
    p1-->>p20: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p22: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p22: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p17: exc.detail
    p1-->>p14: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p22: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p17: exc.detail
```

> Call sequence diagram shows 30 of 53 interactions; 23 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 16 of 34 (18 omitted); unresolved 9 of 13 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 16 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | unresolved | 2 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/agent.py:_if_none_match_matches.<locals>.normalize` | 46 | - | unresolved | 2 |
| `backend/app/routers/agent.py:_if_none_match_matches` | 45 | [backend/app/routers/agent.py](../modules/routers_agent.md) | internal | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 6, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 7 source steps with known totals: observed: 41, emitted: 34, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_my_agent_work` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `service.get_work` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_my_agent_work"]
    s2["2. service.get_work"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s5["5. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s6["6. exc.detail"]
    s7["7. getattr"]
    s8["8. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s9["9. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s10["10. HTTPException"]
    s11["11. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. HTTPException"]
    s1 -. "service.get_work(actor, limit=limit, cursor=cursor)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s8
    s3 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    b0["mutation response.headers.update"]
    s1 -. "mutation response.headers.update" .-> b0
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
    classDef boundary stroke:#b45309,stroke-dasharray: 4 2
    class b0 boundary
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_my_agent_work` | `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `response: Response`, `limit: int`, `cursor: Optional[str]`, `if_none_match: Annotated[Optional[str], Header(alias='If-None-Match')]` | `status` | `cache_headers[...]` | `Response(...)`, `decision` |
| `service.get_work` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_my_agent_work | service.get_work | 1125 | `service.get_work(actor, limit=limit, cursor=cursor)` |
| get_my_agent_work | _handle_agent_error | 1127 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 487 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 489 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 491 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 493 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 493 | `str(exc)` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 495 | `str(exc)` |
| _handle_agent_error | HTTPException | 496 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 497 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 498 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

| Kind | Target | Step | Line |
|---|---|---|---:|
| mutation | `response.headers.update` | `get_my_agent_work` | 1142 |

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_my_agent_work` | `service.get_work` | 1125 |
| external_call | `_handle_agent_error` | `isinstance` | 487 |
| external_call | `_handle_agent_error` | `isinstance` | 489 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 491 |
| external_call | `_handle_agent_error` | `getattr` | 493 |
| external_call | `_handle_agent_error` | `HTTPException` | 496 |
| external_call | `_handle_agent_error` | `isinstance` | 497 |
| external_call | `_handle_agent_error` | `HTTPException` | 498 |
| step_limit | `get_my_agent_work` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_my_agent_work` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
