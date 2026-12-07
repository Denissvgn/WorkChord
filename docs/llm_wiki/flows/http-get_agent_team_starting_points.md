# get_agent_team_starting_points

**Entry point:** `get_agent_team_starting_points` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_starting_points
    participant p1 as service.starting_points
    participant p2 as str(…).rstrip
    participant p3 as str (backend/app/routers/agent…agent_team_starting_points)
    participant p4 as _handle_agent_error
    participant p5 as isinstance
    participant p6 as getattr
    participant p7 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p8 as HTTPException
    participant p9 as exc.detail
    p0-->>p1: service.starting_points(actor, server_url=...)
    p0-->>p2: str(…).rstrip('/')
    p0-->>p3: str (backend/app/routers/agent…agent_team_starting_points)(request.base_url)
    p0->>p4: _handle_agent_error
    p4-->>p5: isinstance(exc, AgentPermissionError)
    p4-->>p6: getattr(exc, 'code', 'agent_permission_denied')
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p8: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p4-->>p5: isinstance(exc, AgentRoutingConflictError)
    p4-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p4-->>p9: exc.detail
    p4-->>p5: isinstance(exc, AgentTeamSetupConflictError)
    p4-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p4-->>p9: exc.detail
    p4-->>p5: isinstance(exc, TaskVersionConflictError)
    p4-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p4-->>p9: exc.detail
    p4-->>p5: isinstance(exc, AgentConflictError)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p4-->>p5: isinstance(exc, LookupError)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p8: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p4-->>p5: isinstance(exc, ValueError)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p7: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p8: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
```

> Call sequence diagram shows 30 of 30 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 24 of 24 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 20, emitted: 16, omitted: 4. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_starting_points` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.starting_points` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent…agent_team_starting_points)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `14` | `10` | `4` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_team_starting_points"]
    s2["2. service.starting_points"]
    s3["3. str(…).rstrip"]
    s4["4. str (backend/app/routers/agent…agent_team_starting_points)"]
    s5["5. _handle_agent_error"]
    s6["6. isinstance"]
    s7["7. getattr"]
    s8["8. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s9["9. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s10["10. HTTPException"]
    s11["11. isinstance"]
    s12["12. HTTPException"]
    s1 -. "service.starting_points(actor, server_url=...)" .-> s2
    s1 -. "str(…).rstrip('/')" .-> s3
    s1 -. "str (backend/app/routers/agent…agent_team_starting_points)(request.base_url)" .-> s4
    s1 -->|"_handle_agent_error(exc, structured=True)"| s5
    s5 -. "isinstance(exc, AgentPermissionError)" .-> s6
    s5 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s5 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s8
    s5 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s9
    s5 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s5 -. "isinstance(exc, AgentRoutingConflictError)" .-> s11
    s5 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s5 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_team_starting_points` | `request: Request`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]` | - | `response.headers[...]` | `result` |
| `service.starting_points` | - | - | - | - |
| `str(…).rstrip` | - | - | - | - |
| `str (backend/app/routers/agent…agent_team_starting_points)` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_starting_points | service.starting_points | 571 | `service.starting_points(actor, server_url=...)` |
| get_agent_team_starting_points | str(…).rstrip | 571 | `str(request.base_url).rstrip('/')` |
| get_agent_team_starting_points | str (backend/app/routers/agent…agent_team_starting_points) | 571 | `str(request.base_url)` |
| get_agent_team_starting_points | _handle_agent_error | 573 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 342 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 344 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 344 | `str(exc)` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 346 | `str(exc)` |
| _handle_agent_error | HTTPException | 348 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 349 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 350 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_starting_points` | `service.starting_points` | 571 |
| unresolved_call | `get_agent_team_starting_points` | `str(request.base_url).rstrip` | 571 |
| external_call | `_handle_agent_error` | `isinstance` | 342 |
| external_call | `_handle_agent_error` | `getattr` | 344 |
| external_call | `_handle_agent_error` | `HTTPException` | 348 |
| external_call | `_handle_agent_error` | `isinstance` | 349 |
| external_call | `_handle_agent_error` | `HTTPException` | 350 |
| step_limit | `get_agent_team_starting_points` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_team_starting_points` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
