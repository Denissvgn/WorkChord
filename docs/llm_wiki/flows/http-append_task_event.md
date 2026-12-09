# append_task_event

**Entry point:** `append_task_event` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as append_task_event
    participant p1 as _handle_agent_error
    participant p2 as TaskEventResponse
    participant p3 as HTTPException (backend/app/routers/agent.py:append_task_event)
    participant p4 as service.append_task_event
    participant p5 as service.event_to_payload
    participant p6 as isinstance
    participant p7 as exc.detail
    participant p8 as getattr
    participant p9 as str
    participant p10 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_agent_error
    p0->>p2: TaskEventResponse
    p0-->>p3: HTTPException (backend/app/routers/agent.py:append_task_event)(status_code=status.HTTP_404_NOT_FOUND, detail='Task not found')
    p0-->>p4: service.append_task_event(task_id, actor, data, idempotency_key)
    p0-->>p5: service.event_to_payload(event.payload)
    p1-->>p6: isinstance(exc, AgentPermissionError)
    p1-->>p6: isinstance(exc, AgentTeamSetupPermissionError)
    p1-->>p7: exc.detail
    p1-->>p8: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p9: str(exc)
    p1-->>p9: str(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p6: isinstance(exc, AgentRoutingConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance(exc, AgentTeamSetupConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance(exc, TaskVersionConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance(exc, AgentConflictError)
    p1-->>p9: str(exc)
    p1-->>p9: str(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p6: isinstance(exc, LookupError)
    p1-->>p9: str(exc)
    p1-->>p9: str(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p6: isinstance(exc, ReviewRefused)
```

> Call sequence diagram shows 30 of 37 interactions; 7 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 22 of 28 (6 omitted); unresolved 6 of 7 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 6 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 1, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 24, emitted: 17, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `append_task_event` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.append_task_event` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. append_task_event"]
    s2["2. service.append_task_event"]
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
    s1 -. "service.append_task_event(task_id, actor, data, idempotency_key)" .-> s2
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
| `append_task_event` | `task_id: int`, `data: TaskEventCreate`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentService, Depends(get_agent_service)]`, `idempotency_key: Annotated[Optional[str], Header(alias='Idempotency-Key')]` | `status` | - | `TaskEventResponse(...)` |
| `service.append_task_event` | - | - | - | - |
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
| append_task_event | service.append_task_event | 1732 | `service.append_task_event(task_id, actor, data, idempotency_key)` |
| append_task_event | _handle_agent_error | 1734 | `_handle_agent_error(exc)` |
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
| unresolved_call | `append_task_event` | `service.append_task_event` | 1732 |
| external_call | `_handle_agent_error` | `isinstance` | 484 |
| external_call | `_handle_agent_error` | `isinstance` | 486 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 488 |
| external_call | `_handle_agent_error` | `getattr` | 490 |
| external_call | `_handle_agent_error` | `HTTPException` | 493 |
| external_call | `_handle_agent_error` | `isinstance` | 494 |
| external_call | `_handle_agent_error` | `HTTPException` | 495 |
| step_limit | `append_task_event` | `first 12 steps` | 0 |

## Behavior

This flow starts at `append_task_event` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
