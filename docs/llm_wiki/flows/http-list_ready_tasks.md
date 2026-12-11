# list_ready_tasks

**Entry point:** `list_ready_tasks` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_ready_tasks
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p4 as service.list_ready_tasks
    participant p5 as service.task_service.task_to_response
    participant p6 as exc.detail
    participant p7 as getattr
    participant p8 as str
    participant p9 as HTTPException
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p4: service.list_ready_tasks(…)
    p0-->>p5: service.task_service.task_to_response(task)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p6: exc.detail
    p1-->>p7: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p9: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p9: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p9: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p6: exc.detail
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p8: str(exc)
    p1-->>p8: str(exc)
    p1-->>p9: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, ReviewRefused)
    p1-->>p9: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=...)
    p1-->>p6: exc.detail
```

> Call sequence diagram shows 30 of 37 interactions; 7 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 21 of 28 (7 omitted); unresolved 7 of 7 (0 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 5 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 1, partial: 2, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 30, emitted: 22, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_ready_tasks` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `service.list_ready_tasks` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. list_ready_tasks"]
    s2["2. service.list_ready_tasks"]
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
    s1 -. "service.list_ready_tasks(…)" .-> s2
    s1 -->|"_handle_agent_error(exc)"| s3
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
| `list_ready_tasks` | `actor: Annotated[AgentActor, Depends(get_agent_actor)]`, `service: Annotated[AgentService, Depends(get_agent_service)]`, `iteration_id: Optional[int]`, `tags: Annotated[Optional[list[str]], Query()]`, `priority_min: Optional[int]`, `priority_max: Optional[int]`, `assignee_id: Optional[int]`, `capabilities: Annotated[Optional[list[str]], Query()]` | - | - | `...` |
| `service.list_ready_tasks` | - | - | - | - |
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
| list_ready_tasks | service.list_ready_tasks | 1413 | `service.list_ready_tasks(actor, iteration_id=iteration_id, tags=tags, priority_min=priority_min, priority_max=priority_max, assignee_id=assignee_id, capabilities=capabilities, limit=limit)` |
| list_ready_tasks | _handle_agent_error | 1424 | `_handle_agent_error(exc)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 642 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 644 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 646 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 646 | `str(exc)` |
| _handle_agent_error | str | 648 | `str(exc)` |
| _handle_agent_error | HTTPException | 649 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 650 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 651 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_ready_tasks` | `service.list_ready_tasks` | 1413 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| external_call | `_handle_agent_error` | `isinstance` | 642 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 644 |
| external_call | `_handle_agent_error` | `getattr` | 646 |
| external_call | `_handle_agent_error` | `HTTPException` | 649 |
| external_call | `_handle_agent_error` | `isinstance` | 650 |
| external_call | `_handle_agent_error` | `HTTPException` | 651 |
| step_limit | `list_ready_tasks` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_ready_tasks` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
