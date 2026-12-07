# create_agent_project_update

**Entry point:** `create_agent_project_update` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_agent_project_update
    participant p1 as service.create_project_update
    participant p2 as _handle_agent_error
    participant p3 as isinstance
    participant p4 as getattr
    participant p5 as str
    participant p6 as HTTPException
    participant p7 as exc.detail
    p0-->>p1: service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)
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

Collector observations for 2 source steps with known totals: observed: 22, emitted: 18, omitted: 4. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_agent_project_update` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.create_project_update` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. create_agent_project_update"]
    s2["2. service.create_project_update"]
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
    s1 -. "service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)" .-> s2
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
| `create_agent_project_update` | `project_id: int`, `data: AgentProjectUpdateCreate`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]` | - | - | `...` |
| `service.create_project_update` | - | - | - | - |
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
| create_agent_project_update | service.create_project_update | 1443 | `service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| create_agent_project_update | _handle_agent_error | 1452 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 405 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 407 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 407 | `str(exc)` |
| _handle_agent_error | str | 409 | `str(exc)` |
| _handle_agent_error | HTTPException | 411 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 412 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 413 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 413 | `exc.detail(data not statically known)` |
| _handle_agent_error | isinstance | 414 | `isinstance(exc, AgentTeamSetupConflictError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_agent_project_update` | `service.create_project_update` | 1443 |
| external_call | `_handle_agent_error` | `isinstance` | 405 |
| external_call | `_handle_agent_error` | `getattr` | 407 |
| external_call | `_handle_agent_error` | `HTTPException` | 411 |
| external_call | `_handle_agent_error` | `isinstance` | 412 |
| external_call | `_handle_agent_error` | `HTTPException` | 413 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 413 |
| external_call | `_handle_agent_error` | `isinstance` | 414 |
| step_limit | `create_agent_project_update` | `first 12 steps` | 0 |

## Behavior

This flow starts at `create_agent_project_update` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
