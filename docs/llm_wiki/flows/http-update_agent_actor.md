# update_agent_actor

**Entry point:** `update_agent_actor` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_service](../modules/agent_service.md), [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as update_agent_actor
    participant p1 as require_scope
    participant p2 as _handle_agent_error
    participant p3 as NotFoundError
    participant p4 as actor_has_scope
    participant p5 as AgentPermissionError
    participant p6 as is_plain_lookup_error
    participant p7 as actor_scopes
    participant p8 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p9 as service.db.get
    participant p10 as service.update_actor
    participant p11 as exc.detail
    participant p12 as getattr
    participant p13 as str
    participant p14 as HTTPException
    p0->>p1: require_scope
    p0->>p2: _handle_agent_error
    p0->>p3: NotFoundError
    p1->>p4: actor_has_scope
    p1->>p5: AgentPermissionError
    p2->>p6: is_plain_lookup_error
    p4->>p7: actor_scopes
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p9: service.db.get(AgentActor, actor_id)
    p0-->>p10: service.update_actor(actor, actor_id, data, drain_held_work=drain_held_work)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p11: exc.detail
    p2-->>p12: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p13: str(exc)
    p2-->>p13: str(exc)
    p2-->>p14: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p14: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p11: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p2-->>p14: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p11: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p2-->>p14: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p11: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p2-->>p13: str(exc)
    p2-->>p13: str(exc)
    p2-->>p14: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p2-->>p13: str(exc)
```

> Call sequence diagram shows 30 of 44 interactions; 14 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 17 of 30 (13 omitted); unresolved 6 of 7 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/services/agent_service.py:actor_scopes` | 4 | - | external | 2 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 32 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 11 | - | external | 9 |
| `backend/app/routers/agent.py:_handle_agent_error` | 11 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 5, partial: 1, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 35, emitted: 28, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `update_agent_actor` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `require_scope` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `actor_has_scope` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `actor_scopes` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `json.loads` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `AgentPermissionError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `NotFoundError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.update_actor` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. update_agent_actor"]
    s2["2. require_scope"]
    s3["3. actor_has_scope"]
    s4["4. actor_scopes"]
    s5["5. json.loads"]
    s6["6. isinstance (backend/app/services/agent_service.py:actor_scopes)"]
    s7["7. AgentPermissionError"]
    s8["8. service.db.get"]
    s9["9. NotFoundError"]
    s10["10. service.update_actor"]
    s11["11. _handle_agent_error"]
    s12["12. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s1 -->|"require_scope(actor, 'admin')"| s2
    s2 -->|"actor_has_scope(actor, scope)"| s3
    s3 -->|"actor_scopes(actor)"| s4
    s4 -. "json.loads(actor.scopes)" .-> s5
    s4 -. "isinstance (backend/app/services/agent_service.py:actor_scopes)(scopes, list)" .-> s6
    s2 -->|"AgentPermissionError(...)"| s7
    s1 -. "service.db.get(AgentActor, actor_id)" .-> s8
    s1 -->|"NotFoundError('Agent actor not found')"| s9
    s1 -. "service.update_actor(actor, actor_id, data, drain_held_work=drain_held_work)" .-> s10
    s1 -->|"_handle_agent_error(exc, structured=True)"| s11
    s11 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/agent_service.md"
    click s3 "../modules/agent_service.md"
    click s4 "../modules/agent_service.md"
    click s7 "../modules/agent_service.md"
    click s9 "../modules/not_found.md"
    click s11 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `update_agent_actor` | `actor_id: int`, `data: AgentActorUpdate`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentWorkService, Depends(get_agent_work_service)]`, `drain_held_work: Annotated[bool, Query()]` | `AgentActor` | - | `...` |
| `require_scope` | `actor: AgentActor`, `scope: str` | - | - | - |
| `actor_has_scope` | `actor: AgentActor`, `scope: str` | - | - | `...` |
| `actor_scopes` | `actor: AgentActor` | `json` | - | `...` |
| `json.loads` | - | - | - | - |
| `isinstance (backend/app/services/agent_service.py:actor_scopes)` | - | - | - | - |
| `AgentPermissionError` | - | - | - | - |
| `service.db.get` | - | - | - | - |
| `NotFoundError` | - | - | - | - |
| `service.update_actor` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| update_agent_actor | require_scope | 1246 | `require_scope(actor, 'admin')` |
| require_scope | actor_has_scope | 215 | `actor_has_scope(actor, scope)` |
| actor_has_scope | actor_scopes | 154 | `actor_scopes(actor)` |
| actor_scopes | json.loads | 146 | `json.loads(actor.scopes)` |
| actor_scopes | isinstance (backend/app/services/agent_service.py:actor_scopes) | 149 | `isinstance(scopes, list)` |
| require_scope | AgentPermissionError | 216 | `AgentPermissionError(...)` |
| update_agent_actor | service.db.get | 1247 | `service.db.get(AgentActor, actor_id)` |
| update_agent_actor | NotFoundError | 1248 | `NotFoundError('Agent actor not found')` |
| update_agent_actor | service.update_actor | 1249 | `service.update_actor(actor, actor_id, data, drain_held_work=drain_held_work)` |
| update_agent_actor | _handle_agent_error | 1251 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 640 | `isinstance(exc, AgentPermissionError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `actor_scopes` | `json.loads` | 146 |
| external_call | `actor_scopes` | `isinstance` | 149 |
| unresolved_call | `update_agent_actor` | `service.db.get` | 1247 |
| unresolved_call | `update_agent_actor` | `service.update_actor` | 1249 |
| external_call | `_handle_agent_error` | `isinstance` | 640 |
| step_limit | `update_agent_actor` | `first 12 steps` | 0 |

## Behavior

This flow starts at `update_agent_actor` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
