# get_agent_team_setup_status

**Entry point:** `get_agent_team_setup_status` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_project_access](../modules/app_project_access.md), [not_found](../modules/not_found.md), [refusal_next_steps](../modules/refusal_next_steps.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_setup_status
    participant p1 as _handle_agent_error
    participant p2 as with_access_notice
    participant p3 as project_access_notice
    participant p4 as with_next_step
    participant p5 as next_step_for
    participant p6 as is_plain_lookup_error
    participant p7 as _fill
    participant p8 as getattr (backend/app/routers/agent…et_agent_team_setup_status)
    participant p9 as service.status
    participant p10 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p11 as status.model_copy
    participant p12 as exc.detail
    participant p13 as ProjectAccessNotice.model_validate
    participant p14 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p15 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p16 as HTTPException
    p0->>p1: _handle_agent_error
    p0->>p2: with_access_notice
    p2->>p3: project_access_notice
    p3->>p4: with_next_step
    p4->>p5: next_step_for
    p1->>p6: is_plain_lookup_error
    p5->>p7: _fill
    p0-->>p8: getattr (backend/app/routers/agent…et_agent_team_setup_status)(request.state, 'authority', None)
    p0-->>p9: service.status(actor, topology_key=topology_key)
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p11: status.model_copy(update={...})
    p1-->>p12: exc.detail
    p2-->>p13: ProjectAccessNotice.model_validate(notice)
    p1-->>p14: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p1-->>p15: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p15: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p16: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p1-->>p16: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p12: exc.detail
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p1-->>p16: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p12: exc.detail
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p1-->>p16: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p12: exc.detail
    p1-->>p10: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p1-->>p15: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p1-->>p15: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
```

> Call sequence diagram shows 30 of 51 interactions; 21 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 16 of 31 (15 omitted); unresolved 7 of 12 (5 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | external | 11 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 24 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 3 | - | unresolved | 1 |
| `backend/app/refusal_next_steps.py:_fill` | 42 | - | external | 2 |
| `backend/app/refusal_next_steps.py:_fill` | 42 | - | unresolved | 2 |
| `backend/app/refusal_next_steps.py:next_step_for` | 41 | - | unresolved | 1 |
| `backend/app/refusal_next_steps.py:next_step_for` | 41 | [backend/app/refusal_next_steps.py](../modules/refusal_next_steps.md) | internal | 1 |
| `backend/app/refusal_next_steps.py:with_next_step` | 40 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 9; effect analysis evaluated: 8, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 54, emitted: 47, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_setup_status` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.status` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_team_setup_status"]
    s2["2. service.status"]
    s3["3. _handle_agent_error"]
    s4["4. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s5["5. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s6["6. exc.detail"]
    s7["7. getattr (backend/app/routers/agent.py:_handle_agent_error)"]
    s8["8. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s9["9. str (backend/app/routers/agent.py:_handle_agent_error)"]
    s10["10. HTTPException"]
    s11["11. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. HTTPException"]
    s1 -. "service.status(actor, topology_key=topology_key)" .-> s2
    s1 -->|"_handle_agent_error(exc, structured=True)"| s3
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s4
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s5
    s3 -. "exc.detail(data not statically known)" .-> s6
    s3 -. "getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')" .-> s7
    s3 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s8
    s3 -. "str (backend/app/routers/agent.py:_handle_agent_error)(exc)" .-> s9
    s3 -. "HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)" .-> s10
    s3 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)" .-> s11
    s3 -. "HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_team_setup_status` | `request: Request`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `topology_key: Annotated[Optional[str], Query()]` | - | `response.headers[...]`, `response.headers[...]` | `result` |
| `service.status` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |
| `getattr (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `str (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `HTTPException` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_setup_status | service.status | 1079 | `service.status(actor, topology_key=topology_key)` |
| get_agent_team_setup_status | _handle_agent_error | 1081 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 642 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 644 | `exc.detail(data not statically known)` |
| _handle_agent_error | getattr (backend/app/routers/agent.py:_handle_agent_error) | 646 | `getattr(exc, 'code', 'agent_permission_denied')` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 646 | `str(exc)` |
| _handle_agent_error | str (backend/app/routers/agent.py:_handle_agent_error) | 648 | `str(exc)` |
| _handle_agent_error | HTTPException | 649 | `HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 650 | `isinstance(exc, AgentRoutingConflictError)` |
| _handle_agent_error | HTTPException | 651 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_setup_status` | `service.status` | 1079 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| external_call | `_handle_agent_error` | `isinstance` | 642 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 644 |
| external_call | `_handle_agent_error` | `getattr` | 646 |
| external_call | `_handle_agent_error` | `HTTPException` | 649 |
| external_call | `_handle_agent_error` | `isinstance` | 650 |
| external_call | `_handle_agent_error` | `HTTPException` | 651 |
| step_limit | `get_agent_team_setup_status` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_team_setup_status` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
