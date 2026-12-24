# apply_agent_team_connection

**Entry point:** `apply_agent_team_connection` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [config](../modules/config.md), [not_found](../modules/not_found.md), [public_origin](../modules/public_origin.md), and 2 more

**Complete modules touched:**

- [agent_team_setup](../modules/agent_team_setup.md)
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
    participant p2 as _handle_team_setup_error
    participant p3 as AgentPlanningCommandContext
    participant p4 as configured_public_origin
    participant p5 as _handle_agent_error
    participant p6 as get_settings
    participant p7 as validation_error_item
    participant p8 as is_plain_lookup_error
    participant p9 as Settings
    participant p10 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p11 as service.apply_connection
    participant p12 as str(…).rstrip
    participant p13 as str (backend/app/utils/public_…gin.py:external_server_url)
    participant p14 as exc.errors
    participant p15 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p16 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p17 as (…).strip
    participant p18 as error.get
    participant p19 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p20 as list
    participant p21 as urlsplit
    participant p22 as exc.detail
    participant p23 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p24 as (…).get
    participant p25 as str (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: external_server_url
    p0->>p2: _handle_team_setup_error
    p0->>p3: AgentPlanningCommandContext
    p1->>p4: configured_public_origin
    p2->>p5: _handle_agent_error
    p4->>p6: get_settings
    p2->>p7: validation_error_item
    p5->>p8: is_plain_lookup_error
    p6->>p9: Settings
    p2-->>p10: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p0-->>p11: service.apply_connection(actor, data, command=command, server_url=external_server_url(...))
    p1-->>p12: str(…).rstrip('/')
    p1-->>p13: str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)
    p2-->>p14: exc.errors(include_url=False)
    p2-->>p10: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p2-->>p15: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p2-->>p16: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p2-->>p15: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p4-->>p17: (…).strip
    p7-->>p18: error.get('type', 'value_error')
    p5-->>p19: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p7-->>p20: list(error.get(...))
    p5-->>p19: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p4-->>p21: urlsplit(raw)
    p7-->>p18: error.get('loc', (...))
    p5-->>p22: exc.detail
    p7-->>p18: error.get('msg', 'Request validation failed')
    p5-->>p23: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p7-->>p24: (…).get('error')
    p5-->>p25: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
```

> Call sequence diagram shows 30 of 65 interactions; 35 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 40 (28 omitted); unresolved 9 of 15 (6 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 14 | - | unresolved | 2 |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 14 | - | external | 4 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 12 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 32 | - | external | 22 |
| `backend/app/routers/agent.py:_handle_agent_error` | 32 | - | unresolved | 4 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 53 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 11; effect analysis evaluated: 8, partial: 1, unavailable: 2. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 53, emitted: 46, omitted: 7. Unavailable totals are excluded.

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
| `_handle_team_setup_error` | `available` | `evaluated` | `available` | `7` | `7` | `0` |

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
    s12["12. _handle_team_setup_error"]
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
    s1 -->|"_handle_team_setup_error(exc)"| s12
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
| `_handle_team_setup_error` | `exc: Exception` | `ValidationError`, `AgentPlanningCommandContext`, `_COMMAND_HEADERS`, `ManifestRuleError`, `status` | `error[...]` | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| apply_agent_team_connection | AgentPlanningCommandContext | 946 | `AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| apply_agent_team_connection | service.apply_connection | 951 | `service.apply_connection(actor, data, command=command, server_url=external_server_url(...))` |
| apply_agent_team_connection | external_server_url | 951 | `external_server_url(request)` |
| external_server_url | configured_public_origin | 35 | `configured_public_origin(data not statically known)` |
| configured_public_origin | (…).strip | 13 | `(get_settings().public_base_url or '').strip(data not statically known)` |
| configured_public_origin | get_settings | 13 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| configured_public_origin | urlsplit | 17 | `urlsplit(raw)` |
| external_server_url | str(…).rstrip | 35 | `str(request.base_url).rstrip('/')` |
| external_server_url | str (backend/app/utils/public_…gin.py:external_server_url) | 35 | `str(request.base_url)` |
| apply_agent_team_connection | _handle_team_setup_error | 953 | `_handle_team_setup_error(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `apply_agent_team_connection` | `service.apply_connection` | 951 |
| unresolved_call | `configured_public_origin` | `(get_settings().public_base_url or '').strip` | 13 |
| external_call | `configured_public_origin` | `urlsplit` | 17 |
| unresolved_call | `external_server_url` | `str(request.base_url).rstrip` | 35 |
| step_limit | `apply_agent_team_connection` | `first 12 steps` | 0 |

## Behavior

This flow starts at `apply_agent_team_connection` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
