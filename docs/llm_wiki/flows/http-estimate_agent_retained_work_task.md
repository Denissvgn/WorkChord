# estimate_agent_retained_work_task

**Entry point:** `estimate_agent_retained_work_task` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as estimate_agent_retained_work_task
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p4 as service.estimate_retained_work
    participant p5 as exc.detail
    participant p6 as getattr
    participant p7 as str
    participant p8 as HTTPException
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p4: service.estimate_retained_work(actor, task_id, data, idempotency_key=idempotency_key, rationale=..., correlation_id=correlation_id)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p5: exc.detail
    p1-->>p6: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p7: str(exc)
    p1-->>p7: str(exc)
    p1-->>p8: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p5: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p5: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p5: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p7: str(exc)
    p1-->>p7: str(exc)
    p1-->>p8: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p7: str(exc)
    p1-->>p7: str(exc)
    p1-->>p8: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, ReviewRefused)
    p1-->>p8: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
    p1-->>p5: exc.detail
    p1-->>p7: str(exc)
```

> Call sequence diagram shows 30 of 36 interactions; 6 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 22 of 28 (6 omitted); unresolved 6 of 6 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 4 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 29, emitted: 22, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `estimate_agent_retained_work_task` | `available` | `evaluated` | `available` | `9` | `9` | `0` |
| `service.estimate_retained_work` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. estimate_agent_retained_work_task"]
    s2["2. service.estimate_retained_work"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s5["5. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s6["6. exc.detail"]
    s7["7. getattr"]
    s8["8. str"]
    s9["9. str"]
    s10["10. HTTPException"]
    s11["11. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. HTTPException"]
    s1 -. "service.estimate_retained_work(actor, task_id, data, idempotency_key=idempotency_key, rationale=..., correlation_id=correlation_id)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str(exc)" .-> s8
    s3 -. "str(exc)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `estimate_agent_retained_work_task` | `task_id: int`, `data: AgentRetainedEstimate`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]`, `encoded_rationale: EncodedAgentRationale` | - | - | `...` |
| `service.estimate_retained_work` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| estimate_agent_retained_work_task | service.estimate_retained_work | 1908 | `service.estimate_retained_work(actor, task_id, data, idempotency_key=idempotency_key, rationale=..., correlation_id=correlation_id)` |
| estimate_agent_retained_work_task | _handle_agent_error | 1917 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 653 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 655 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 657 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 659 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 659 | `str(exc)` |
| _handle_agent_error | str | 661 | `str(exc)` |
| _handle_agent_error | HTTPException | 662 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 663 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 664 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `estimate_agent_retained_work_task` | `service.estimate_retained_work` | 1908 |
| external_call | `_handle_agent_error` | `isinstance` | 653 |
| external_call | `_handle_agent_error` | `isinstance` | 655 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 657 |
| external_call | `_handle_agent_error` | `getattr` | 659 |
| external_call | `_handle_agent_error` | `HTTPException` | 662 |
| external_call | `_handle_agent_error` | `isinstance` | 663 |
| external_call | `_handle_agent_error` | `HTTPException` | 664 |
| step_limit | `estimate_agent_retained_work_task` | `first 12 steps` | 0 |

## Behavior

This flow starts at `estimate_agent_retained_work_task` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
