# finish_agent_run

**Entry point:** `finish_agent_run` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md), [schemas_agent](../modules/schemas_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as finish_agent_run
    participant p1 as _handle_agent_error
    participant p2 as _run_response
    participant p3 as AgentRunResponse
    participant p4 as is_plain_lookup_error
    participant p5 as HTTPException (backend/app/routers/agent.py:finish_agent_run)
    participant p6 as service.finish_run
    participant p7 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p8 as service.event_to_payload
    participant p9 as exc.detail
    participant p10 as service.list_to_payload
    participant p11 as getattr
    participant p12 as str
    participant p13 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_agent_error
    p0->>p2: _run_response
    p2->>p3: AgentRunResponse
    p1->>p4: is_plain_lookup_error
    p0-->>p5: HTTPException (backend/app/routers/agent.py:finish_agent_run)(status_code=status.HTTP_404_NOT_FOUND, detail='Run not found')
    p0-->>p6: service.finish_run(run_id, actor, data)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p8: service.event_to_payload(run.run_metadata)
    p1-->>p9: exc.detail
    p2-->>p10: service.list_to_payload(run.artifact_links)
    p1-->>p11: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p12: str(exc)
    p1-->>p12: str(exc)
    p1-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p9: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p9: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p9: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p12: str(exc)
    p1-->>p12: str(exc)
    p1-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p12: str(exc)
    p1-->>p12: str(exc)
```

> Call sequence diagram shows 30 of 41 interactions; 11 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 19 of 29 (10 omitted); unresolved 7 of 8 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 8 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 3, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 29, emitted: 22, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `finish_agent_run` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.finish_run` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. finish_agent_run"]
    s2["2. service.finish_run"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s5["5. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s6["6. exc.detail"]
    s7["7. getattr"]
    s8["8. str"]
    s9["9. str"]
    s10["10. HTTPException (backend/app/routers/agent.py:_handle_agent_error)"]
    s11["11. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. HTTPException (backend/app/routers/agent.py:_handle_agent_error)"]
    s1 -. "service.finish_run(run_id, actor, data)" .-> s2
    s1 -->|"_handle_agent_error(exc)"| s3
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str(exc)" .-> s8
    s3 -. "str(exc)" .-> s9
    s3 -. "HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `finish_agent_run` | `run_id: int`, `data: AgentRunFinish`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentService, Depends(get_agent_service)]` | `status` | - | `_run_response(...)` |
| `service.finish_run` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| finish_agent_run | service.finish_run | 2134 | `service.finish_run(run_id, actor, data)` |
| finish_agent_run | _handle_agent_error | 2136 | `_handle_agent_error(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 642 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 644 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 646 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 646 | `str(exc)` |
| _handle_agent_error | str | 648 | `str(exc)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent.py:_handle_agent_error) | 649 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 650 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent.py:_handle_agent_error) | 651 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `finish_agent_run` | `service.finish_run` | 2134 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| external_call | `_handle_agent_error` | `isinstance` | 642 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 644 |
| external_call | `_handle_agent_error` | `getattr` | 646 |
| external_call | `_handle_agent_error` | `HTTPException` | 649 |
| external_call | `_handle_agent_error` | `isinstance` | 650 |
| external_call | `_handle_agent_error` | `HTTPException` | 651 |
| step_limit | `finish_agent_run` | `first 12 steps` | 0 |

## Behavior

This flow starts at `finish_agent_run` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
