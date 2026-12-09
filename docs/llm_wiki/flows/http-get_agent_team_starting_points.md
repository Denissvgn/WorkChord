# get_agent_team_starting_points

**Entry point:** `get_agent_team_starting_points` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [config](../modules/config.md), [public_origin](../modules/public_origin.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_starting_points
    participant p1 as external_server_url
    participant p2 as _handle_agent_error
    participant p3 as configured_public_origin
    participant p4 as get_settings
    participant p5 as Settings
    participant p6 as isinstance
    participant p7 as service.starting_points
    participant p8 as str(…).rstrip
    participant p9 as str (backend/app/utils/public_…gin.py:external_server_url)
    participant p10 as exc.detail
    participant p11 as getattr
    participant p12 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p13 as HTTPException
    p0->>p1: external_server_url
    p0->>p2: _handle_agent_error
    p1->>p3: configured_public_origin
    p3->>p4: get_settings
    p4->>p5: Settings
    p2-->>p6: isinstance(exc, AgentPermissionError)
    p0-->>p7: service.starting_points(actor, server_url=external_server_url(...))
    p1-->>p8: str(…).rstrip('/')
    p2-->>p6: isinstance(exc, AgentTeamSetupPermissionError)
    p1-->>p9: str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)
    p2-->>p10: exc.detail
    p2-->>p11: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p12: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p12: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p13: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p6: isinstance(exc, AgentRoutingConflictError)
    p2-->>p13: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p6: isinstance(exc, AgentTeamSetupConflictError)
    p2-->>p13: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p6: isinstance(exc, TaskVersionConflictError)
    p2-->>p13: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail
    p2-->>p6: isinstance(exc, AgentConflictError)
    p2-->>p12: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p12: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p13: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
    p2-->>p6: isinstance(exc, LookupError)
    p2-->>p12: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
```

> Call sequence diagram shows 30 of 42 interactions; 12 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 19 of 29 (10 omitted); unresolved 6 of 8 (2 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/public_origin.py:configured_public_origin` | 4 | - | unresolved | 1 |
| `backend/app/utils/public_origin.py:configured_public_origin` | 4 | - | external | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 11 | - | external | 9 |
| `backend/app/routers/agent.py:_handle_agent_error` | 11 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 4, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 30, emitted: 23, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_starting_points` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.starting_points` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `external_server_url` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `configured_public_origin` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `urlsplit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |
| `isinstance` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_team_starting_points"]
    s2["2. service.starting_points"]
    s3["3. external_server_url"]
    s4["4. configured_public_origin"]
    s5["5. (…).strip"]
    s6["6. get_settings"]
    s7["7. Settings"]
    s8["8. urlsplit"]
    s9["9. str(…).rstrip"]
    s10["10. str (backend/app/utils/public_…gin.py:external_server_url)"]
    s11["11. _handle_agent_error"]
    s12["12. isinstance"]
    s1 -. "service.starting_points(actor, server_url=external_server_url(...))" .-> s2
    s1 -->|"external_server_url(request)"| s3
    s3 -->|"configured_public_origin(data not statically known)"| s4
    s4 -. "(…).strip(data not statically known)" .-> s5
    s4 -->|"get_settings(data not statically known)"| s6
    s6 -->|"Settings(data not statically known)"| s7
    s4 -. "urlsplit(raw)" .-> s8
    s3 -. "str(…).rstrip('/')" .-> s9
    s3 -. "str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)" .-> s10
    s1 -->|"_handle_agent_error(exc, structured=True)"| s11
    s11 -. "isinstance(exc, AgentPermissionError)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/public_origin.md"
    click s4 "../modules/public_origin.md"
    click s6 "../modules/config.md"
    click s7 "../modules/config.md"
    click s11 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_team_starting_points` | `request: Request`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]` | - | `response.headers[...]` | `result` |
| `service.starting_points` | - | - | - | - |
| `external_server_url` | `request: Request` | - | - | `...` |
| `configured_public_origin` | - | - | - | `None`, `None`, `None`, `...` |
| `(…).strip` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `urlsplit` | - | - | - | - |
| `str(…).rstrip` | - | - | - | - |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |
| `isinstance` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_starting_points | service.starting_points | 722 | `service.starting_points(actor, server_url=external_server_url(...))` |
| get_agent_team_starting_points | external_server_url | 722 | `external_server_url(request)` |
| external_server_url | configured_public_origin | 35 | `configured_public_origin(data not statically known)` |
| configured_public_origin | (…).strip | 13 | `(get_settings().public_base_url or '').strip(data not statically known)` |
| configured_public_origin | get_settings | 13 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| configured_public_origin | urlsplit | 17 | `urlsplit(raw)` |
| external_server_url | str(…).rstrip | 35 | `str(request.base_url).rstrip('/')` |
| external_server_url | str (backend/app/utils/public_…gin.py:external_server_url) | 35 | `str(request.base_url)` |
| get_agent_team_starting_points | _handle_agent_error | 724 | `_handle_agent_error(exc, structured=True)` |
| _handle_agent_error | isinstance | 484 | `isinstance(exc, AgentPermissionError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_starting_points` | `service.starting_points` | 722 |
| unresolved_call | `configured_public_origin` | `(get_settings().public_base_url or '').strip` | 13 |
| external_call | `configured_public_origin` | `urlsplit` | 17 |
| unresolved_call | `external_server_url` | `str(request.base_url).rstrip` | 35 |
| external_call | `_handle_agent_error` | `isinstance` | 484 |
| step_limit | `get_agent_team_starting_points` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_team_starting_points` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
