# list_agent_assignments_page

**Entry point:** `list_agent_assignments_page` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_agent_assignments_page
    participant p1 as service.list_assignments_for_people_page
    participant p2 as service.list_assignments_page
    participant p3 as _handle_agent_error
    participant p4 as isinstance
    participant p5 as getattr
    participant p6 as str
    participant p7 as HTTPException
    participant p8 as exc.detail
    p0-->>p1: service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)
    p0-->>p2: service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)
    p0->>p3: _handle_agent_error
    p3-->>p4: isinstance(exc, AgentPermissionError)
    p3-->>p5: getattr(exc, 'code', 'agent_permission_denied')
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p3-->>p4: isinstance(exc, AgentRoutingConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, AgentTeamSetupConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, TaskVersionConflictError)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p8: exc.detail
    p3-->>p4: isinstance(exc, AgentConflictError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p3-->>p4: isinstance(exc, LookupError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    p3-->>p4: isinstance(exc, ValueError)
    p3-->>p6: str(exc)
    p3-->>p6: str(exc)
    p3-->>p7: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
```

> Call sequence diagram shows 29 of 29 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 23 (0 omitted); unresolved 5 of 5 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 24, emitted: 20, omitted: 4. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_agent_assignments_page` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `service.list_assignments_for_people_page` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.list_assignments_page` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `14` | `10` | `4` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_agent_assignments_page"]
    s2["2. service.list_assignments_for_people_page"]
    s3["3. service.list_assignments_page"]
    s4["4. _handle_agent_error"]
    s5["5. isinstance"]
    s6["6. getattr"]
    s7["7. str"]
    s8["8. str"]
    s9["9. HTTPException"]
    s10["10. isinstance"]
    s11["11. HTTPException"]
    s12["12. exc.detail"]
    s1 -. "service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)" .-> s2
    s1 -. "service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)" .-> s3
    s1 -->|"_handle_agent_error(exc, structured=True)"| s4
    s4 -. "isinstance(exc, AgentPermissionError)" .-> s5
    s4 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s6
    s4 -. "str(exc)" .-> s7
    s4 -. "str(exc)" .-> s8
    s4 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s9
    s4 -. "isinstance(exc, AgentRoutingConflictError)" .-> s10
    s4 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s11
    s4 -. "exc.detail(data not statically known)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s4 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_agent_assignments_page` | `actor: Annotated[AgentActor \| None, Depends(get_assignment_reader)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `task_id: Optional[int]`, `actor_id: Optional[int]`, `purpose: Optional[str]`, `state: Optional[str]`, `limit: int`, `cursor: Optional[str]` | - | - | `...`, `...` |
| `service.list_assignments_for_people_page` | - | - | - | - |
| `service.list_assignments_page` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError`, `status` | - | - |
| `isinstance` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_agent_assignments_page | service.list_assignments_for_people_page | 904 | `service.list_assignments_for_people_page(task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)` |
| list_agent_assignments_page | service.list_assignments_page | 908 | `service.list_assignments_page(actor, task_id=task_id, actor_id=actor_id, purpose=purpose, state=state, limit=limit, cursor=cursor)` |
| list_agent_assignments_page | _handle_agent_error | 913 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 405 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | getattr | 407 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 407 | `str(exc)` |
| _handle_agent_error | str | 409 | `str(exc)` |
| _handle_agent_error | HTTPException | 411 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance | 412 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 413 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_agent_error | exc.detail | 413 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_agent_assignments_page` | `service.list_assignments_for_people_page` | 904 |
| unresolved_call | `list_agent_assignments_page` | `service.list_assignments_page` | 908 |
| external_call | `_handle_agent_error` | `isinstance` | 405 |
| external_call | `_handle_agent_error` | `getattr` | 407 |
| external_call | `_handle_agent_error` | `HTTPException` | 411 |
| external_call | `_handle_agent_error` | `isinstance` | 412 |
| external_call | `_handle_agent_error` | `HTTPException` | 413 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 413 |
| step_limit | `list_agent_assignments_page` | `first 12 steps` | 0 |

## Behavior

Reads every assignment of the caller's scope one stable page at a time, with the same filters, scope and projection as the plain listing. Pages are ordered by assignment id, not queue order; following the cursor until it reports no more returns each row present for the whole read exactly once, even if its rank or actor changes meanwhile, and rows created during the read may appear.
