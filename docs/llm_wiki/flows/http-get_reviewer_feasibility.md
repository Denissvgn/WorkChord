# get_reviewer_feasibility

**Entry point:** `get_reviewer_feasibility` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [app_authority](../modules/app_authority.md), [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_reviewer_feasibility
    participant p1 as refuse_person_without_agent_key
    participant p2 as _handle_agent_error
    participant p3 as AuthorityError
    participant p4 as is_plain_lookup_error
    participant p5 as HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)
    participant p6 as service.db.info.get
    participant p7 as service.db.get
    participant p8 as service.reviewer_feasibility
    participant p9 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p10 as exc.detail
    participant p11 as getattr
    participant p12 as str
    participant p13 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: refuse_person_without_agent_key
    p0->>p2: _handle_agent_error
    p1->>p3: AuthorityError
    p2->>p4: is_plain_lookup_error
    p0-->>p5: HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)(status_code=401, detail='A PM agent credential is required')
    p0-->>p6: service.db.info.get('authority')
    p0-->>p6: service.db.info.get('agent_request_key')
    p0-->>p7: service.db.get(AgentActor, authority.actor_id)
    p0-->>p8: service.reviewer_feasibility(task_id, actor, data)
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p2-->>p10: exc.detail
    p2-->>p11: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p12: str(exc)
    p2-->>p12: str(exc)
    p2-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p2-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p2-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p9: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p2-->>p12: str(exc)
    p2-->>p12: str(exc)
    p2-->>p13: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p2-->>p12: str(exc)
```

> Call sequence diagram shows 30 of 42 interactions; 12 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 18 of 29 (11 omitted); unresolved 8 of 9 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 30 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 9 | - | external | 9 |
| `backend/app/routers/agent.py:_handle_agent_error` | 9 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 3, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 27, emitted: 20, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_reviewer_feasibility` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.db.info.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `refuse_person_without_agent_key` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `AuthorityError` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.db.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `service.reviewer_feasibility` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_reviewer_feasibility"]
    s2["2. service.db.info.get"]
    s3["3. service.db.info.get"]
    s4["4. refuse_person_without_agent_key"]
    s5["5. AuthorityError"]
    s6["6. HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)"]
    s7["7. service.db.get"]
    s8["8. service.reviewer_feasibility"]
    s9["9. _handle_agent_error"]
    s10["10. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s11["11. isinstance (backend/app/routers/agent.py:_handle_agent_error)"]
    s12["12. exc.detail"]
    s1 -. "service.db.info.get('authority')" .-> s2
    s1 -. "service.db.info.get('agent_request_key')" .-> s3
    s1 -->|"refuse_person_without_agent_key(authority)"| s4
    s4 -->|"AuthorityError('agent_key_required', 'This request needs an agent key; signing in does not provide one.')"| s5
    s1 -. "HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)(status_code=401, detail='A PM agent credential is required')" .-> s6
    s1 -. "service.db.get(AgentActor, authority.actor_id)" .-> s7
    s1 -. "service.reviewer_feasibility(task_id, actor, data)" .-> s8
    s1 -->|"_handle_agent_error(exc, structured=True)"| s9
    s9 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)" .-> s10
    s9 -. "isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)" .-> s11
    s9 -. "exc.detail(data not statically known)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s4 "../modules/app_authority.md"
    click s5 "../modules/app_authority.md"
    click s9 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_reviewer_feasibility` | `task_id: int`, `data: Annotated[ReviewerFeasibilityRequest, Query()]`, `service: Annotated[AgentRoutingService, Depends(get_agent_routing_service)]` | `AgentActor` | - | `...` |
| `service.db.info.get` | - | - | - | - |
| `service.db.info.get` | - | - | - | - |
| `refuse_person_without_agent_key` | `authority` | - | - | `none` |
| `AuthorityError` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility)` | - | - | - | - |
| `service.db.get` | - | - | - | - |
| `service.reviewer_feasibility` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent.py:_handle_agent_error)` | - | - | - | - |
| `exc.detail` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_reviewer_feasibility | service.db.info.get | 1275 | `service.db.info.get('authority')` |
| get_reviewer_feasibility | service.db.info.get | 1276 | `service.db.info.get('agent_request_key')` |
| get_reviewer_feasibility | refuse_person_without_agent_key | 1277 | `refuse_person_without_agent_key(authority)` |
| refuse_person_without_agent_key | AuthorityError | 49 | `AuthorityError('agent_key_required', 'This request needs an agent key; signing in does not provide one.')` |
| get_reviewer_feasibility | HTTPException (backend/app/routers/agent…y:get_reviewer_feasibility) | 1278 | `HTTPException(status_code=401, detail='A PM agent credential is required')` |
| get_reviewer_feasibility | service.db.get | 1279 | `service.db.get(AgentActor, authority.actor_id)` |
| get_reviewer_feasibility | service.reviewer_feasibility | 1281 | `service.reviewer_feasibility(task_id, actor, data)` |
| get_reviewer_feasibility | _handle_agent_error | 1283 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 649 | `isinstance(exc, AgentPermissionError)` |
| _handle_agent_error | isinstance (backend/app/routers/agent.py:_handle_agent_error) | 651 | `isinstance(exc, AgentTeamSetupPermissionError)` |
| _handle_agent_error | exc.detail | 653 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_reviewer_feasibility` | `service.db.info.get` | 1275 |
| unresolved_call | `get_reviewer_feasibility` | `service.db.info.get` | 1276 |
| external_call | `get_reviewer_feasibility` | `HTTPException` | 1278 |
| unresolved_call | `get_reviewer_feasibility` | `service.db.get` | 1279 |
| unresolved_call | `get_reviewer_feasibility` | `service.reviewer_feasibility` | 1281 |
| external_call | `_handle_agent_error` | `isinstance` | 649 |
| external_call | `_handle_agent_error` | `isinstance` | 651 |
| unresolved_call | `_handle_agent_error` | `exc.detail` | 653 |
| step_limit | `get_reviewer_feasibility` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_reviewer_feasibility` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
