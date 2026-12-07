# get_agent_team_topology

**Entry point:** `get_agent_team_topology` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_topology
    participant p1 as service.topology
    participant p2 as _handle_agent_error
    participant p3 as isinstance
    participant p4 as getattr
    participant p5 as str
    participant p6 as HTTPException
    participant p7 as exc.detail
    p0-->>p1: service.topology(reader, topology_key=topology_key)
    p0->>p2: _handle_agent_error
    p2-->>p3: isinstance(exc, AgentPermissionError)
    p2-->>p4: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p3: isinstance(exc, AgentRoutingConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, AgentTeamSetupConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, TaskVersionConflictError)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p7: exc.detail
    p2-->>p3: isinstance(exc, AgentConflictError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p2-->>p3: isinstance(exc, LookupError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p2-->>p3: isinstance(exc, ValueError)
    p2-->>p5: str(exc)
    p2-->>p5: str(exc)
    p2-->>p6: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
```

> Call sequence diagram shows 28 of 28 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 23 (0 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.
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
| `get_agent_team_topology` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.topology` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `14` | `10` | `4` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_team_topology"]
    s2["2. service.topology"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance"]
    s5["5. getattr"]
    s6["6. str"]
    s7["7. str"]
    s8["8. HTTPException"]
    s9["9. isinstance"]
    s10["10. HTTPException"]
    s11["11. exc.detail"]
    s12["12. isinstance"]
    s1 -. "service.topology(reader, topology_key=topology_key)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance(exc, AgentPermissionError)" .-> s4
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s5
    s3 -. "str(exc)" .-> s6
    s3 -. "str(exc)" .-> s7
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s8
    s3 -. "isinstance(exc, AgentRoutingConflictError)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s10
    s3 -. "exc.detail(data not statically known)" .-> s11
    s3 -. "isinstance(exc, AgentTeamSetupConflictError)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_team_topology` | `response: Response`, `reader: Annotated[AgentActor \| None, Depends(get_topology_reader)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `topology_key: Annotated[Optional[str], Query()]` | - | `response.headers[...]` | `result` |
| `service.topology` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_topology | service.topology | 590 | `service.topology(reader, topology_key=topology_key)` |
| get_agent_team_topology | _handle_agent_error | 592 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 342 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 344 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 344 | `str(exc)` |
| _handle_agent_error | str | 346 | `str(exc)` |
| _handle_agent_error | HTTPException | 348 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 349 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 350 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 350 | `exc.detail(data not statically known)` |
| _handle_agent_error | isinstance | 351 | `isinstance(exc, AgentTeamSetupConflictError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_topology` | `service.topology` | 590 |
| external_call | `_handle_agent_error` | `isinstance` | 342 |
| external_call | `_handle_agent_error` | `getattr` | 344 |
| external_call | `_handle_agent_error` | `HTTPException` | 348 |
| external_call | `_handle_agent_error` | `isinstance` | 349 |
| external_call | `_handle_agent_error` | `HTTPException` | 350 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 350 |
| external_call | `_handle_agent_error` | `isinstance` | 351 |
| step_limit | `get_agent_team_topology` | `first 12 steps` | 0 |

## Behavior

Returns the team's members with actor identity, role, profile, lifecycle, runtime readiness, model binding keys and `runtime_ref`, never credential references, handoffs or acknowledgement payloads. An agent key reads on the status rule (an operator any topology, a PM only its bound one). Without one, people with a workspace role, trusted-local browsers, their paired observers and operators read any topology; a project role alone gets 401. The topology and its status are read inside the internal authority boundary after that admission.
