# apply_agent_team_connection

**Entry point:** `apply_agent_team_connection` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [config](../modules/config.md), [not_found](../modules/not_found.md), [public_origin](../modules/public_origin.md), [routers_agent](../modules/routers_agent.md), and 1 more

**Complete modules touched:**

- [config](../modules/config.md)
- [not_found](../modules/not_found.md)
- [public_origin](../modules/public_origin.md)
- [routers_agent](../modules/routers_agent.md)
- [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as apply_agent_team_connection
    participant p1 as external_server_url
    participant p2 as _handle_agent_error
    participant p3 as AgentPlanningCommandContext
    participant p4 as configured_public_origin
    participant p5 as get_settings
    participant p6 as is_plain_lookup_error
    participant p7 as Settings
    participant p8 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p9 as service.apply_connection
    participant p10 as str(…).rstrip
    participant p11 as str (backend/app/utils/public_…gin.py:external_server_url)
    participant p12 as exc.detail
    participant p13 as getattr
    participant p14 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p15 as HTTPException
    p0->>p1: external_server_url
    p0->>p2: _handle_agent_error
    p0->>p3: AgentPlanningCommandContext
    p1->>p4: configured_public_origin
    p4->>p5: get_settings
    p2->>p6: is_plain_lookup_error
    p5->>p7: Settings
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p0-->>p9: service.apply_connection(actor, data, command=command, server_url=external_server_url(...))
    p1-->>p10: str(…).rstrip('/')
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p1-->>p11: str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)
    p2-->>p12: exc.detail
    p2-->>p13: getattr(exc, 'code', 'agent_permission_denied')
    p2-->>p14: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p14: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p15: HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p15: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupConflictError)
    p2-->>p15: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p2-->>p15: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p12: exc.detail
    p2-->>p8: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentConflictError)
    p2-->>p14: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p14: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p2-->>p15: HTTPException(status_code=status.HTTP_409_CONFLICT, detail=detail)
```

> Call sequence diagram shows 30 of 45 interactions; 15 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 17 of 30 (13 omitted); unresolved 6 of 8 (2 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/utils/public_origin.py:configured_public_origin` | 5 | - | unresolved | 1 |
| `backend/app/utils/public_origin.py:configured_public_origin` | 5 | - | external | 1 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 33 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_agent_error` | 12 | - | external | 10 |
| `backend/app/routers/agent.py:_handle_agent_error` | 12 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 8; effect analysis evaluated: 5, partial: 1, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 38, emitted: 31, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `apply_agent_team_connection` | `available` | `evaluated` | `available` | `11` | `11` | `0` |
| `AgentPlanningCommandContext` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.apply_connection` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `external_server_url` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `configured_public_origin` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `urlsplit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `10` | `7` |

```mermaid
flowchart LR
    s1["1. apply_agent_team_connection"]
    s2["2. AgentPlanningCommandContext"]
    s3["3. service.apply_connection"]
    s4["4. external_server_url"]
    s5["5. configured_public_origin"]
    s6["6. (…).strip"]
    s7["7. get_settings"]
    s8["8. Settings"]
    s9["9. urlsplit"]
    s10["10. str(…).rstrip"]
    s11["11. str (backend/app/utils/public_…gin.py:external_server_url)"]
    s12["12. _handle_agent_error"]
    s1 -->|"AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)"| s2
    s1 -. "service.apply_connection(actor, data, command=command, server_url=external_server_url(...))" .-> s3
    s1 -->|"external_server_url(request)"| s4
    s4 -->|"configured_public_origin(data not statically known)"| s5
    s5 -. "(…).strip(data not statically known)" .-> s6
    s5 -->|"get_settings(data not statically known)"| s7
    s7 -->|"Settings(data not statically known)"| s8
    s5 -. "urlsplit(raw)" .-> s9
    s4 -. "str(…).rstrip('/')" .-> s10
    s4 -. "str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)" .-> s11
    s1 -->|"_handle_agent_error(exc, structured=True)"| s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/schemas_agent_planning.md"
    click s4 "../modules/public_origin.md"
    click s5 "../modules/public_origin.md"
    click s7 "../modules/config.md"
    click s8 "../modules/config.md"
    click s12 "../modules/routers_agent.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `apply_agent_team_connection` | `request: Request`, `response: Response`, `data: AgentTeamConnectApplyRequest`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]` | - | `response.headers[...]`, `response.headers[...]` | `result` |
| `AgentPlanningCommandContext` | - | - | - | - |
| `service.apply_connection` | - | - | - | - |
| `external_server_url` | `request: Request` | - | - | `...` |
| `configured_public_origin` | - | - | - | `None`, `None`, `None`, `...` |
| `(…).strip` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `urlsplit` | - | - | - | - |
| `str(…).rstrip` | - | - | - | - |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception`, `structured: bool` | `AgentPermissionError`, `AgentTeamSetupPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `AgentTeamSetupConflictError`, `status`, `TaskVersionConflictError` | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| apply_agent_team_connection | AgentPlanningCommandContext | 904 | `AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| apply_agent_team_connection | service.apply_connection | 909 | `service.apply_connection(actor, data, command=command, server_url=external_server_url(...))` |
| apply_agent_team_connection | external_server_url | 909 | `external_server_url(request)` |
| external_server_url | configured_public_origin | 35 | `configured_public_origin(data not statically known)` |
| configured_public_origin | (…).strip | 13 | `(get_settings().public_base_url or '').strip(data not statically known)` |
| configured_public_origin | get_settings | 13 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| configured_public_origin | urlsplit | 17 | `urlsplit(raw)` |
| external_server_url | str(…).rstrip | 35 | `str(request.base_url).rstrip('/')` |
| external_server_url | str (backend/app/utils/public_…gin.py:external_server_url) | 35 | `str(request.base_url)` |
| apply_agent_team_connection | _handle_agent_error | 911 | `_handle_agent_error(exc, structured=True)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `apply_agent_team_connection` | `service.apply_connection` | 909 |
| unresolved_call | `configured_public_origin` | `(get_settings().public_base_url or '').strip` | 13 |
| external_call | `configured_public_origin` | `urlsplit` | 17 |
| unresolved_call | `external_server_url` | `str(request.base_url).rstrip` | 35 |
| step_limit | `apply_agent_team_connection` | `first 12 steps` | 0 |

## Behavior

This flow starts at `apply_agent_team_connection` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
