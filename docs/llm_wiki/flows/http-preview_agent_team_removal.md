# preview_agent_team_removal

**Entry point:** `preview_agent_team_removal` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as preview_agent_team_removal
    participant p1 as _handle_team_setup_error
    participant p2 as _handle_agent_error
    participant p3 as validation_error_item
    participant p4 as is_plain_lookup_error
    participant p5 as HTTPException (backend/app/routers/agent…preview_agent_team_removal)
    participant p6 as service.preview_removal
    participant p7 as str (backend/app/routers/agent…preview_agent_team_removal)
    participant p8 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p9 as exc.errors
    participant p10 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p11 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p12 as error.get
    participant p13 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p14 as list
    participant p15 as exc.detail
    participant p16 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p17 as (…).get
    participant p18 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p19 as getattr (backend/app/schemas/agent…p.py:validation_error_item)
    participant p20 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    participant p21 as isinstance (backend/app/schemas/agent…p.py:validation_error_item)
    participant p22 as (…).items
    p0->>p1: _handle_team_setup_error
    p1->>p2: _handle_agent_error
    p1->>p3: validation_error_item
    p2->>p4: is_plain_lookup_error
    p0-->>p5: HTTPException (backend/app/routers/agent…preview_agent_team_removal)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p0-->>p6: service.preview_removal(topology_key)
    p0-->>p7: str (backend/app/routers/agent…preview_agent_team_removal)(exc)
    p1-->>p8: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p1-->>p9: exc.errors(include_url=False)
    p1-->>p8: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p1-->>p10: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p1-->>p11: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p1-->>p10: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p3-->>p12: error.get('type', 'value_error')
    p2-->>p13: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p3-->>p14: list(error.get(...))
    p2-->>p13: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p3-->>p12: error.get('loc', (...))
    p2-->>p15: exc.detail
    p3-->>p12: error.get('msg', 'Request validation failed')
    p2-->>p16: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p3-->>p17: (…).get('error')
    p2-->>p18: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p3-->>p12: error.get('ctx')
    p2-->>p18: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p3-->>p19: getattr (backend/app/schemas/agent…p.py:validation_error_item)(cause, 'code', None)
    p2-->>p20: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p3-->>p21: isinstance (backend/app/schemas/agent…p.py:validation_error_item)(code, str)
    p2-->>p13: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p3-->>p22: (…).items
```

> Call sequence diagram shows 30 of 58 interactions; 28 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 17 of 40 (23 omitted); unresolved 9 of 13 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 7 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 5 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 25 | - | external | 19 |
| `backend/app/routers/agent.py:_handle_agent_error` | 25 | - | unresolved | 4 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 46 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 5, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 43, emitted: 36, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `preview_agent_team_removal` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.preview_removal` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…preview_agent_team_removal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent…preview_agent_team_removal)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_team_setup_error` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `validation_error_item` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `list` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. preview_agent_team_removal"]
    s2["2. service.preview_removal"]
    s3["3. HTTPException (backend/app/routers/agent…preview_agent_team_removal)"]
    s4["4. str (backend/app/routers/agent…preview_agent_team_removal)"]
    s5["5. _handle_team_setup_error"]
    s6["6. isinstance (backend/app/routers/agent…y:_handle_team_setup_error)"]
    s7["7. validation_error_item"]
    s8["8. error.get"]
    s9["9. list"]
    s10["10. error.get"]
    s11["11. error.get"]
    s12["12. (…).get"]
    s1 -. "service.preview_removal(topology_key)" .-> s2
    s1 -. "HTTPException (backend/app/routers/agent…preview_agent_team_removal)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))" .-> s3
    s1 -. "str (backend/app/routers/agent…preview_agent_team_removal)(exc)" .-> s4
    s1 -->|"_handle_team_setup_error(exc)"| s5
    s5 -. "isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)" .-> s6
    s5 -->|"validation_error_item(error)"| s7
    s7 -. "error.get('type', 'value_error')" .-> s8
    s7 -. "list(error.get(...))" .-> s9
    s7 -. "error.get('loc', (...))" .-> s10
    s7 -. "error.get('msg', 'Request validation failed')" .-> s11
    s7 -. "(…).get('error')" .-> s12
    click s1 "../modules/routers_agent.md"
    click s5 "../modules/routers_agent.md"
    click s7 "../modules/agent_team_setup.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `preview_agent_team_removal` | `topology_key: str`, `response: Response`, `operator: Annotated[AgentActor, Depends(require_team_removal_operator)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]` | `NotFoundError`, `status` | `response.headers[...]` | `...` |
| `service.preview_removal` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…preview_agent_team_removal)` | - | - | - | - |
| `str (backend/app/routers/agent…preview_agent_team_removal)` | - | - | - | - |
| `_handle_team_setup_error` | `exc: Exception` | `ValidationError`, `AgentPlanningCommandContext`, `_COMMAND_HEADERS`, `ManifestRuleError`, `status` | `error[...]` | - |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | - | - | - | - |
| `validation_error_item` | `error: Mapping[str, Any]` | - | `item[...]`, `item[...]` | `item` |
| `error.get` | - | - | - | - |
| `list` | - | - | - | - |
| `error.get` | - | - | - | - |
| `error.get` | - | - | - | - |
| `(…).get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| preview_agent_team_removal | service.preview_removal | 1024 | `service.preview_removal(topology_key)` |
| preview_agent_team_removal | HTTPException (backend/app/routers/agent…preview_agent_team_removal) | 1026 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))` |
| preview_agent_team_removal | str (backend/app/routers/agent…preview_agent_team_removal) | 1026 | `str(exc)` |
| preview_agent_team_removal | _handle_team_setup_error | 1028 | `_handle_team_setup_error(exc)` |
| _handle_team_setup_error | isinstance (backend/app/routers/agent…y:_handle_team_setup_error) | 709 | `isinstance(exc, ValidationError)` |
| _handle_team_setup_error | validation_error_item | 710 | `validation_error_item(error)` |
| validation_error_item | error.get | 150 | `error.get('type', 'value_error')` |
| validation_error_item | list | 151 | `list(error.get(...))` |
| validation_error_item | error.get | 151 | `error.get('loc', (...))` |
| validation_error_item | error.get | 152 | `error.get('msg', 'Request validation failed')` |
| validation_error_item | (…).get | 154 | `(error.get('ctx') or {}).get('error')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `preview_agent_team_removal` | `service.preview_removal` | 1024 |
| external_call | `preview_agent_team_removal` | `HTTPException` | 1026 |
| external_call | `_handle_team_setup_error` | `isinstance` | 709 |
| unresolved_call | `validation_error_item` | `error.get` | 150 |
| unresolved_call | `validation_error_item` | `error.get` | 151 |
| unresolved_call | `validation_error_item` | `error.get` | 152 |
| unresolved_call | `validation_error_item` | `(error.get('ctx') or {}).get` | 154 |
| step_limit | `preview_agent_team_removal` | `first 12 steps` | 0 |

## Behavior

This flow starts at `preview_agent_team_removal` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
