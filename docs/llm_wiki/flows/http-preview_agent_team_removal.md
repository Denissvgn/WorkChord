# preview_agent_team_removal

**Entry point:** `preview_agent_team_removal` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_agent_team_removal
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as HTTPException (backend/app/routers/agent…preview_agent_team_removal)
    participant p4 as service.preview_removal
    participant p5 as str (backend/app/routers/agent…preview_agent_team_removal)
    participant p6 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p7 as exc.detail
    participant p8 as getattr
    participant p9 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p10 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p0-->>p3: HTTPException (backend/app/routers/agent…preview_agent_team_removal)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p0-->>p4: service.preview_removal(topology_key)
    p0-->>p5: str (backend/app/routers/agent…preview_agent_team_removal)(exc)
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p7: exc.detail
    p1-->>p8: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p9: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p6: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, ReviewRefused)
    p1-->>p10: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
```

> Call sequence diagram shows 30 of 38 interactions; 8 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 30 (7 omitted); unresolved 5 of 6 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 26 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 5 | - | unresolved | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 5 | - | external | 5 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 28, emitted: 21, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_agent_team_removal` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.preview_removal` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…preview_agent_team_removal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent…preview_agent_team_removal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_agent_team_removal"]
    s2["2. service.preview_removal"]
    s3["3. HTTPException (backend/app/routers/agent…preview_agent_team_removal)"]
    s4["4. str (backend/app/routers/agent…preview_agent_team_removal)"]
    s5["5. _handle_agent_error"]
    s6["6. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s7["7. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s8["8. exc.detail"]
    s9["9. getattr"]
    s10["10. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s11["11. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. HTTPException (backend/app/routers/agent.py:_handle_agent_error)"]
    s1 -. "service.preview_removal(topology_key)" .-> s2
    s1 -. "HTTPException (backend/app/routers/agent…preview_agent_team_removal)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))" .-> s3
    s1 -. "str (backend/app/routers/agent…preview_agent_team_removal)(exc)" .-> s4
    s1 -->|"_handle_agent_error(exc, structured=True)"| s5
    s5 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s6
    s5 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s7
    s5 -. "exc.detail(data not statically known)" .-> s8
    s5 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s9
    s5 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s10
    s5 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s11
    s5 -. "HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s5 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_agent_team_removal` | `topology_key: str`, `response: Response`, `operator: Annotated[AgentActor, Depends(require_team_removal_operator)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]` | `NotFoundError`, `status` | `response.headers[...]` | `...` |
| `service.preview_removal` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…preview_agent_team_removal)` | - | - | - | - |
| `str (backend/app/routers/agent…preview_agent_team_removal)` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_agent_team_removal | service.preview_removal | 982 | `service.preview_removal(topology_key)` |
| preview_agent_team_removal | HTTPException (backend/app/routers/agent…preview_agent_team_removal) | 984 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))` |
| preview_agent_team_removal | str (backend/app/routers/agent…preview_agent_team_removal) | 984 | `str(exc)` |
| preview_agent_team_removal | _handle_agent_error | 986 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 642 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 644 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 646 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 646 | `str(exc)` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 648 | `str(exc)` |
| _handle_agent_error | HTTPException (backend/app/routers/agent.py:_handle_agent_error) | 649 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `preview_agent_team_removal` | `service.preview_removal` | 982 |
| external_call | `preview_agent_team_removal` | `HTTPException` | 984 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| external_call | `_handle_agent_error` | `isinstance` | 642 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 644 |
| external_call | `_handle_agent_error` | `getattr` | 646 |
| external_call | `_handle_agent_error` | `HTTPException` | 649 |
| step_limit | `preview_agent_team_removal` | `first 12 steps` | 0 |

## Behavior

This flow starts at `preview_agent_team_removal` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
