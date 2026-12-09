# create_task_routing_assessment

**Entry point:** `create_task_routing_assessment` (`http`)
**Source:** [routers_agent_planning](../modules/routers_agent_planning.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent_planning](../modules/routers_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_task_routing_assessment
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p4 as service.create_assessment
    participant p5 as HTTPException
    participant p6 as str
    participant p7 as exc.detail
    participant p8 as isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p4: service.create_assessment(task_id, actor, data, command=command)
    p1-->>p5: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))
    p1-->>p6: str(exc)
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p5: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p5: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p5: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p1-->>p6: str(exc)
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TriageConflictError)
    p1-->>p5: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p1-->>p6: str(exc)
    p1-->>p5: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p1-->>p6: str(exc)
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, SourceLinkRefused)
    p1-->>p5: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail(...))
    p1-->>p7: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, RoutingTermsRefusedError)
    p1-->>p5: HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=str(...))
    p1-->>p6: str(exc)
    p1-->>p3: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, ValueError)
    p1-->>p5: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p1-->>p6: str(exc)
    p2-->>p8: isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, LookupError)
```

> Call sequence diagram shows 30 of 31 interactions; 1 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 24 of 25 (1 omitted); unresolved 4 of 4 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 19 | - | external | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 26, emitted: 18, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_task_routing_assessment` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.create_assessment` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `9` | `8` |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_task_routing_assessment"]
    s2["2. service.create_assessment"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)"]
    s5["5. HTTPException"]
    s6["6. str"]
    s7["7. isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)"]
    s8["8. HTTPException"]
    s9["9. exc.detail"]
    s10["10. isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)"]
    s11["11. HTTPException"]
    s12["12. exc.detail"]
    s1 -. "service.create_assessment(task_id, actor, data, command=command)" .-> s2
    s1 -->|"_handle_agent_error(exc)"| s3
    s3 -. "isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s4
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))" .-> s5
    s3 -. "str(exc)" .-> s6
    s3 -. "isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s7
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s8
    s3 -. "exc.detail(data not statically known)" .-> s9
    s3 -. "isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)" .-> s10
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s11
    s3 -. "exc.detail(data not statically known)" .-> s12
    click s1 "../modules/routers_agent_planning.md"
    click s3 "../modules/routers_agent_planning.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_task_routing_assessment` | `task_id: int`, `data: TaskRoutingAssessmentCommand`, `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)]`, `command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]` | - | - | `...` |
| `service.create_assessment` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `TaskVersionConflictError`, `status`, `AgentConflictError`, `status` | - | - |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_task_routing_assessment | service.create_assessment | 242 | `service.create_assessment(task_id, actor, data, command=command)` |
| create_task_routing_assessment | _handle_agent_error | 249 | `_handle_agent_error(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent…ing.py:_handle_agent_error) | 112 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | HTTPException | 113 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))` |
| _handle_agent_error | str | 113 | `str(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent…ing.py:_handle_agent_error) | 114 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 115 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 115 | `exc.detail(data not statically known)` |
| _handle_agent_error | isinstance (backend/app/routers/agent…ing.py:_handle_agent_error) | 116 | `isinstance(exc, TaskVersionConflictError)` |
| _handle_agent_error | HTTPException | 117 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 117 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_task_routing_assessment` | `service.create_assessment` | 242 |
| external_call | `_handle_agent_error` | `isinstance` | 112 |
| external_call | `_handle_agent_error` | `HTTPException` | 113 |
| external_call | `_handle_agent_error` | `isinstance` | 114 |
| external_call | `_handle_agent_error` | `HTTPException` | 115 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 115 |
| external_call | `_handle_agent_error` | `isinstance` | 116 |
| external_call | `_handle_agent_error` | `HTTPException` | 117 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 117 |
| step_limit | `create_task_routing_assessment` | `first 12 steps` | 0 |

## Behavior

This flow starts at `create_task_routing_assessment` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
