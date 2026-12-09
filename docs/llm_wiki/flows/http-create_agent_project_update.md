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
    participant p1 as _handle_agent_error
    participant p2 as isinstance
    participant p3 as service.create_project_update
    participant p4 as exc.detail
    participant p5 as getattr
    participant p6 as str
    participant p7 as HTTPException
    p0->>p1: _handle_agent_error
    p1-->>p2: isinstance(exc, AgentPermissionError)
    p0-->>p3: service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)
    p1-->>p2: isinstance(exc, AgentTeamSetupPermissionError)
    p1-->>p4: exc.detail
    p1-->>p5: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p6: str(exc)
    p1-->>p6: str(exc)
    p1-->>p7: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p2: isinstance(exc, AgentRoutingConflictError)
    p1-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p4: exc.detail
    p1-->>p2: isinstance(exc, AgentTeamSetupConflictError)
    p1-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p4: exc.detail
    p1-->>p2: isinstance(exc, TaskVersionConflictError)
    p1-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p4: exc.detail
    p1-->>p2: isinstance(exc, AgentConflictError)
    p1-->>p6: str(exc)
    p1-->>p6: str(exc)
    p1-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p2: isinstance(exc, LookupError)
    p1-->>p6: str(exc)
    p1-->>p6: str(exc)
    p1-->>p7: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p2: isinstance(exc, ReviewRefused)
    p1-->>p7: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
    p1-->>p4: exc.detail
    p1-->>p6: str(exc)
```

> Call sequence diagram shows 30 of 34 interactions; 4 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 27 (4 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 4 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 25, emitted: 18, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_agent_project_update` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.create_project_update` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_agent_project_update"]
    s2["2. service.create_project_update"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance"]
    s5["5. isinstance"]
    s6["6. exc.detail"]
    s7["7. getattr"]
    s8["8. str"]
    s9["9. str"]
    s10["10. HTTPException"]
    s11["11. isinstance"]
    s12["12. HTTPException"]
    s1 -. "service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str(exc)" .-> s8
    s3 -. "str(exc)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_agent_project_update` | `project_id: int`, `data: AgentProjectUpdateCreate`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]` | - | - | `...` |
| `service.create_project_update` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_agent_project_update | service.create_project_update | 1572 | `service.create_project_update(actor, project_id, data, idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| create_agent_project_update | _handle_agent_error | 1581 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 484 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance | 486 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 488 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 490 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 490 | `str(exc)` |
| _handle_agent_error | str | 492 | `str(exc)` |
| _handle_agent_error | HTTPException | 493 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 494 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 495 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_agent_project_update` | `service.create_project_update` | 1572 |
| external_call | `_handle_agent_error` | `isinstance` | 484 |
| external_call | `_handle_agent_error` | `isinstance` | 486 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 488 |
| external_call | `_handle_agent_error` | `getattr` | 490 |
| external_call | `_handle_agent_error` | `HTTPException` | 493 |
| external_call | `_handle_agent_error` | `isinstance` | 494 |
| external_call | `_handle_agent_error` | `HTTPException` | 495 |
| step_limit | `create_agent_project_update` | `first 12 steps` | 0 |

## Behavior

This flow starts at `create_agent_project_update` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
