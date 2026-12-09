# release_task_claim

**Entry point:** `release_task_claim` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as release_task_claim
    participant p1 as _handle_agent_error
    participant p2 as HTTPException (backend/app/routers/agent.py:release_task_claim)
    participant p3 as service.release_claim
    participant p4 as service.task_service.task_to_response
    participant p5 as isinstance
    participant p6 as exc.detail
    participant p7 as getattr
    participant p8 as str
    participant p9 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_agent_error
    p0-->>p2: HTTPException (backend/app/routers/agent.py:release_task_claim)(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')
    p0-->>p3: service.release_claim(task_id, actor, idempotency_key)
    p0-->>p4: service.task_service.task_to_response(task)
    p1-->>p5: isinstance(exc, AgentPermissionError)
    p1-->>p5: isinstance(exc, AgentTeamSetupPermissionError)
    p1-->>p6: exc.detail
    p1-->>p7: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p5: isinstance(exc, AgentRoutingConflictError)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p5: isinstance(exc, AgentTeamSetupConflictError)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p5: isinstance(exc, TaskVersionConflictError)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p5: isinstance(exc, AgentConflictError)
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p5: isinstance(exc, LookupError)
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p5: isinstance(exc, ReviewRefused)
    p1-->>p9: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
```

> Call sequence diagram shows 30 of 36 interactions; 6 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 28 (5 omitted); unresolved 6 of 7 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | unresolved | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 5 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 23, emitted: 16, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `release_task_claim` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.release_claim` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. release_task_claim"]
    s2["2. service.release_claim"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance"]
    s5["5. isinstance"]
    s6["6. exc.detail"]
    s7["7. getattr"]
    s8["8. str"]
    s9["9. str"]
    s10["10. HTTPException (backend/app/routers/agent.py:_handle_agent_error)"]
    s11["11. isinstance"]
    s12["12. HTTPException (backend/app/routers/agent.py:_handle_agent_error)"]
    s1 -. "service.release_claim(task_id, actor, idempotency_key)" .-> s2
    s1 -->|"_handle_agent_error(exc)"| s3
    s3 -. "isinstance(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str(exc)" .-> s8
    s3 -. "str(exc)" .-> s9
    s3 -. "HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `release_task_claim` | `task_id: int`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentService, Depends(get_agent_service)]`, `idempotency_key: Annotated[Optional[str], Header(alias='Idempotency-Key')]` | `status` | - | `service.task_service.task_to_response(...)` |
| `service.release_claim` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| release_task_claim | service.release_claim | 1665 | `service.release_claim(task_id, actor, idempotency_key)` |
| release_task_claim | _handle_agent_error | 1667 | `_handle_agent_error(exc)` |
| _handle_agent_error | isinstance | 484 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance | 486 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 488 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 490 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 490 | `str(exc)` |
| _handle_agent_error | str | 492 | `str(exc)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent.py:_handle_agent_error) | 493 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 494 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent.py:_handle_agent_error) | 495 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `release_task_claim` | `service.release_claim` | 1665 |
| external_call | `_handle_agent_error` | `isinstance` | 484 |
| external_call | `_handle_agent_error` | `isinstance` | 486 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 488 |
| external_call | `_handle_agent_error` | `getattr` | 490 |
| external_call | `_handle_agent_error` | `HTTPException` | 493 |
| external_call | `_handle_agent_error` | `isinstance` | 494 |
| external_call | `_handle_agent_error` | `HTTPException` | 495 |
| step_limit | `release_task_claim` | `first 12 steps` | 0 |

## Behavior

This flow starts at `release_task_claim` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
