# get_agent_team_starting_points

**Entry point:** `get_agent_team_starting_points` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [config](../modules/config.md), [not_found](../modules/not_found.md), [public_origin](../modules/public_origin.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_starting_points
    participant p1 as external_server_url
    participant p2 as _handle_team_setup_error
    participant p3 as configured_public_origin
    participant p4 as _handle_agent_error
    participant p5 as get_settings
    participant p6 as validation_error_item
    participant p7 as is_plain_lookup_error
    participant p8 as Settings
    participant p9 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p10 as service.starting_points
    participant p11 as str(…).rstrip
    participant p12 as str (backend/app/utils/public_…gin.py:external_server_url)
    participant p13 as exc.errors
    participant p14 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p15 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p16 as (…).strip
    participant p17 as error.get
    participant p18 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p19 as list
    participant p20 as urlsplit
    participant p21 as exc.detail
    participant p22 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p23 as (…).get
    participant p24 as str (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: external_server_url
    p0->>p2: _handle_team_setup_error
    p1->>p3: configured_public_origin
    p2->>p4: _handle_agent_error
    p3->>p5: get_settings
    p2->>p6: validation_error_item
    p4->>p7: is_plain_lookup_error
    p5->>p8: Settings
    p2-->>p9: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p0-->>p10: service.starting_points(actor, server_url=external_server_url(...), topology_key=topology_key)
    p1-->>p11: str(…).rstrip('/')
    p1-->>p12: str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)
    p2-->>p13: exc.errors(include_url=False)
    p2-->>p9: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p2-->>p14: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p2-->>p15: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p2-->>p14: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p3-->>p16: (…).strip
    p6-->>p17: error.get('type', 'value_error')
    p4-->>p18: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p6-->>p19: list(error.get(...))
    p4-->>p18: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p3-->>p20: urlsplit(raw)
    p6-->>p17: error.get('loc', (...))
    p4-->>p21: exc.detail
    p6-->>p17: error.get('msg', 'Request validation failed')
    p4-->>p22: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p6-->>p23: (…).get('error')
    p4-->>p24: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p6-->>p17: error.get('ctx')
```

> Call sequence diagram shows 30 of 64 interactions; 34 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 12 of 40 (28 omitted); unresolved 10 of 15 (5 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 13 | - | external | 4 |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 13 | - | unresolved | 1 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 11 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 31 | - | external | 22 |
| `backend/app/routers/agent.py:_handle_agent_error` | 31 | - | unresolved | 4 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 52 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 10; effect analysis evaluated: 8, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 9 source steps with known totals: observed: 49, emitted: 42, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_starting_points` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `service.starting_points` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `external_server_url` | `available` | `evaluated` | `available` | `2` | `2` | `0` |
| `configured_public_origin` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `(…).strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `get_settings` | `available` | `evaluated` | `available` | `1` | `1` | `0` |
| `Settings` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `urlsplit` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str(…).rstrip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_team_setup_error` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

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
    s11["11. _handle_team_setup_error"]
    s12["12. isinstance (backend/app/routers/agent…y:_handle_team_setup_error)"]
    s1 -. "service.starting_points(actor, server_url=external_server_url(...), topology_key=topology_key)" .-> s2
    s1 -->|"external_server_url(request)"| s3
    s3 -->|"configured_public_origin(data not statically known)"| s4
    s4 -. "(…).strip(data not statically known)" .-> s5
    s4 -->|"get_settings(data not statically known)"| s6
    s6 -->|"Settings(data not statically known)"| s7
    s4 -. "urlsplit(raw)" .-> s8
    s3 -. "str(…).rstrip('/')" .-> s9
    s3 -. "str (backend/app/utils/public_…gin.py:external_server_url)(request.base_url)" .-> s10
    s1 -->|"_handle_team_setup_error(exc)"| s11
    s11 -. "isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)" .-> s12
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
| `get_agent_team_starting_points` | `request: Request`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `topology_key: Annotated[str \| None, Query(pattern=STABLE_KEY_PATTERN)]` | - | `response.headers[...]` | `result` |
| `service.starting_points` | - | - | - | - |
| `external_server_url` | `request: Request` | - | - | `...` |
| `configured_public_origin` | - | - | - | `None`, `None`, `None`, `...` |
| `(…).strip` | - | - | - | - |
| `get_settings` | - | - | - | `Settings(...)` |
| `Settings` | - | - | - | - |
| `urlsplit` | - | - | - | - |
| `str(…).rstrip` | - | - | - | - |
| `str (backend/app/utils/public_…gin.py:external_server_url)` | - | - | - | - |
| `_handle_team_setup_error` | `exc: Exception` | `ValidationError`, `AgentPlanningCommandContext`, `_COMMAND_HEADERS`, `ManifestRuleError`, `status` | `error[...]` | - |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_starting_points | service.starting_points | 969 | `service.starting_points(actor, server_url=external_server_url(...), topology_key=topology_key)` |
| get_agent_team_starting_points | external_server_url | 969 | `external_server_url(request)` |
| external_server_url | configured_public_origin | 35 | `configured_public_origin(data not statically known)` |
| configured_public_origin | (…).strip | 13 | `(get_settings().public_base_url or '').strip(data not statically known)` |
| configured_public_origin | get_settings | 13 | `get_settings(data not statically known)` |
| get_settings | Settings | 566 | `Settings(data not statically known)` |
| configured_public_origin | urlsplit | 17 | `urlsplit(raw)` |
| external_server_url | str(…).rstrip | 35 | `str(request.base_url).rstrip('/')` |
| external_server_url | str (backend/app/utils/public_…gin.py:external_server_url) | 35 | `str(request.base_url)` |
| get_agent_team_starting_points | _handle_team_setup_error | 971 | `_handle_team_setup_error(exc)` |
| _handle_team_setup_error | isinstance (backend/app/routers/agent…y:_handle_team_setup_error) | 709 | `isinstance(exc, ValidationError)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_starting_points` | `service.starting_points` | 969 |
| unresolved_call | `configured_public_origin` | `(get_settings().public_base_url or '').strip` | 13 |
| external_call | `configured_public_origin` | `urlsplit` | 17 |
| unresolved_call | `external_server_url` | `str(request.base_url).rstrip` | 35 |
| external_call | `_handle_team_setup_error` | `isinstance` | 709 |
| step_limit | `get_agent_team_starting_points` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_team_starting_points` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
