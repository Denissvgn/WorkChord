# get_reviewer_feasibility

**Entry point:** `get_reviewer_feasibility` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_reviewer_feasibility
    participant p1 as _handle_agent_error
    participant p2 as is_plain_lookup_error
    participant p3 as HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)
    participant p4 as service.db.info.get
    participant p5 as service.db.get
    participant p6 as service.reviewer_feasibility
    participant p7 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p8 as exc.detail
    participant p9 as getattr
    participant p10 as str
    participant p11 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_agent_error
    p1->>p2: is_plain_lookup_error
    p0-->>p3: HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)(status_code=401, detail='A PM agent credential is required')
    p0-->>p4: service.db.info.get('authority')
    p0-->>p4: service.db.info.get('agent_request_key')
    p0-->>p5: service.db.get(AgentActor, authority.actor_id)
    p0-->>p6: service.reviewer_feasibility(task_id, actor, data)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p8: exc.detail
    p1-->>p9: getattr(exc, 'code', 'agent_permission_denied')
    p1-->>p10: str(exc)
    p1-->>p10: str(exc)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p8: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p8: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p8: exc.detail
    p1-->>p7: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p10: str(exc)
    p1-->>p10: str(exc)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p1-->>p10: str(exc)
    p1-->>p10: str(exc)
    p1-->>p11: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
```

> Call sequence diagram shows 30 of 40 interactions; 10 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 20 of 29 (9 omitted); unresolved 8 of 9 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 28 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 7 | - | external | 7 |
| `backend/app/routers/agent.py:_handle_agent_error` | 7 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 3 source steps with known totals: observed: 25, emitted: 18, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_reviewer_feasibility` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.reviewer_feasibility` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_reviewer_feasibility"]
    s2["2. service.db.info.get"]
    s3["3. service.db.info.get"]
    s4["4. HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)"]
    s5["5. service.db.get"]
    s6["6. service.reviewer_feasibility"]
    s7["7. _handle_agent_error"]
    s8["8. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s9["9. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s10["10. exc.detail"]
    s11["11. getattr"]
    s12["12. str"]
    s1 -. "service.db.info.get('authority')" .-> s2
    s1 -. "service.db.info.get('agent_request_key')" .-> s3
    s1 -. "HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)(status_code=401, detail='A PM agent credential is required')" .-> s4
    s1 -. "service.db.get(AgentActor, authority.actor_id)" .-> s5
    s1 -. "service.reviewer_feasibility(task_id, actor, data)" .-> s6
    s1 -->|"_handle_agent_error(exc, structured=True)"| s7
    s7 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s8
    s7 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s9
    s7 -. "exc.detail(data not statically known)" .-> s10
    s7 -. "getattr(exc, 'code', 'agent_permission_denied')" .-> s11
    s7 -. "str(exc)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s7 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_reviewer_feasibility` | `task_id: int`, `data: Annotated[ReviewerFeasibilityRequest, Query()]`, `service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)]` | `AgentActor` | - | `...` |
| `service.db.info.get` | - | - | - | - |
| `service.db.info.get` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)` | - | - | - | - |
| `service.db.get` | - | - | - | - |
| `service.reviewer_feasibility` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_reviewer_feasibility | service.db.info.get | 1270 | `service.db.info.get('authority')` |
| get_reviewer_feasibility | service.db.info.get | 1271 | `service.db.info.get('agent_request_key')` |
| get_reviewer_feasibility | HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility) | 1272 | `HTTPException(status_code=401, detail='A PM agent credential is required')` |
| get_reviewer_feasibility | service.db.get | 1273 | `service.db.get(AgentActor, authority.actor_id)` |
| get_reviewer_feasibility | service.reviewer_feasibility | 1275 | `service.reviewer_feasibility(task_id, actor, data)` |
| get_reviewer_feasibility | _handle_agent_error | 1277 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 644 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 646 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 648 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr | 650 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str | 650 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_reviewer_feasibility` | `service.db.info.get` | 1270 |
| unresolved_call | `get_reviewer_feasibility` | `service.db.info.get` | 1271 |
| external_call | `get_reviewer_feasibility` | `HTTPException` | 1272 |
| unresolved_call | `get_reviewer_feasibility` | `service.db.get` | 1273 |
| unresolved_call | `get_reviewer_feasibility` | `service.reviewer_feasibility` | 1275 |
| external_call | `_handle_agent_error` | `isinstance` | 644 |
| external_call | `_handle_agent_error` | `isinstance` | 646 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 648 |
| external_call | `_handle_agent_error` | `getattr` | 650 |
| step_limit | `get_reviewer_feasibility` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_reviewer_feasibility` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
