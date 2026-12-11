# list_agent_assignments_page

**Entry point:** `list_agent_assignments_page` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_agent_assignments_page
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p4 as service.list_assignments_for_people_page
    participant p5 as service.list_assignments_page
    participant p6 as exc.detail
    participant p7 as getattr
    participant p8 as str
    participant p9 as HTTPException
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p1-->>p3: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p4: service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)
    p0-->>p5: service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)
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
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 25 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 4 | - | external | 5 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 30, emitted: 23, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_agent_assignments_page` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `service.list_assignments_for_people_page` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.list_assignments_page` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_agent_assignments_page"]
    s2["2. service.list_assignments_for_people_page"]
    s3["3. service.list_assignments_page"]
    s4["4. _handle_agent_error"]
    s5["5. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s6["6. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s7["7. exc.detail"]
    s8["8. getattr"]
    s9["9. str"]
    s10["10. str"]
    s11["11. HTTPException"]
    s12["12. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s1 -. "service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)" .-> s2
    s1 -. "service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)" .-> s3
    s1 -->|"_handle_agent_error(exc, structured=True)"| s4
    s4 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s5
    s4 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s6
    s4 -. "exc.detail(data not statically known)" .-> s7
    s4 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s8
    s4 -. "str(exc)" .-> s9
    s4 -. "str(exc)" .-> s10
    s4 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s11
    s4 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s4 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_agent_assignments_page` | `actor: Annotated[AgentActor \| None, Depends(get_assignment_reader)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `task_id: Optional[int]`, `actor_id: Optional[int]`, `purpose: Optional[str]`, `state: Optional[str]`, `limit: int`, `cursor: Optional[str]` | - | - | `...`, `...` |
| `service.list_assignments_for_people_page` | - | - | - | - |
| `service.list_assignments_page` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_agent_assignments_page | service.list_assignments_for_people_page | 1319 | `service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)` |
| list_agent_assignments_page | service.list_assignments_page | 1323 | `service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)` |
| list_agent_assignments_page | _handle_agent_error | 1328 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 642 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 644 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 646 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 646 | `str(exc)` |
| _handle_agent_error | str | 648 | `str(exc)` |
| _handle_agent_error | HTTPException | 649 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 650 | `isinstance(exc, AgentRoutingConflictError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_agent_assignments_page` | `service.list_assignments_for_people_page` | 1319 |
| unresolved_call | `list_agent_assignments_page` | `service.list_assignments_page` | 1323 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| external_call | `_handle_agent_error` | `isinstance` | 642 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 644 |
| external_call | `_handle_agent_error` | `getattr` | 646 |
| external_call | `_handle_agent_error` | `HTTPException` | 649 |
| external_call | `_handle_agent_error` | `isinstance` | 650 |
| step_limit | `list_agent_assignments_page` | `first 12 steps` | 0 |

## Behavior

Reads every assignment of the caller's scope one stable page at a time, with the same filters, scope and projection as the plain listing. Pages are ordered by assignment id, not queue order; following the cursor until it reports no more returns each row present for the whole read exactly once, even if its rank or actor changes meanwhile, and rows created during the read may appear.
