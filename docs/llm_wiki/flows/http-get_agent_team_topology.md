# get_agent_team_topology

**Entry point:** `get_agent_team_topology` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_topology
    participant p1 as _handle_team_setup_error
    participant p2 as _handle_agent_error
    participant p3 as validation_error_item
    participant p4 as is_plain_lookup_error
    participant p5 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p6 as service.topology
    participant p7 as exc.errors
    participant p8 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p9 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p10 as error.get
    participant p11 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p12 as list
    participant p13 as exc.detail
    participant p14 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p15 as (…).get
    participant p16 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p17 as getattr (backend/app/schemas/agent…p.py:validation_error_item)
    participant p18 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    participant p19 as isinstance (backend/app/schemas/agent…p.py:validation_error_item)
    participant p20 as (…).items
    p0->>p1: _handle_team_setup_error
    p1->>p2: _handle_agent_error
    p1->>p3: validation_error_item
    p2->>p4: is_plain_lookup_error
    p1-->>p5: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p0-->>p6: service.topology(reader, topology_key=topology_key)
    p1-->>p7: exc.errors(include_url=False)
    p1-->>p5: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p1-->>p8: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p1-->>p9: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p1-->>p8: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p3-->>p10: error.get('type', 'value_error')
    p2-->>p11: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p3-->>p12: list(error.get(...))
    p2-->>p11: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p3-->>p10: error.get('loc', (...))
    p2-->>p13: exc.detail
    p3-->>p10: error.get('msg', 'Request validation failed')
    p2-->>p14: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p3-->>p15: (…).get('error')
    p2-->>p16: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p3-->>p10: error.get('ctx')
    p2-->>p16: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p3-->>p17: getattr (backend/app/schemas/agent…p.py:validation_error_item)(cause, 'code', None)
    p2-->>p18: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p3-->>p19: isinstance (backend/app/schemas/agent…p.py:validation_error_item)(code, str)
    p2-->>p11: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p3-->>p20: (…).items
    p2-->>p18: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p17: getattr (backend/app/schemas/agent…p.py:validation_error_item)(cause, 'params', None)
```

> Call sequence diagram shows 30 of 56 interactions; 26 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 17 of 38 (21 omitted); unresolved 9 of 13 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 5 | - | external | 1 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 3 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 23 | - | unresolved | 4 |
| `backend/app/routers/agent.py:_handle_agent_error` | 23 | - | external | 18 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 44 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 5, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 41, emitted: 34, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_topology` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.topology` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_team_setup_error` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `validation_error_item` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `list` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `getattr (backend/app/schemas/agent…p.py:validation_error_item)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_agent_team_topology"]
    s2["2. service.topology"]
    s3["3. _handle_team_setup_error"]
    s4["4. isinstance (backend/app/routers/agent…y:_handle_team_setup_error)"]
    s5["5. validation_error_item"]
    s6["6. error.get"]
    s7["7. list"]
    s8["8. error.get"]
    s9["9. error.get"]
    s10["10. (…).get"]
    s11["11. error.get"]
    s12["12. getattr (backend/app/schemas/agent…p.py:validation_error_item)"]
    s1 -. "service.topology(reader, topology_key=topology_key)" .-> s2
    s1 -->|"_handle_team_setup_error(exc)"| s3
    s3 -. "isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)" .-> s4
    s3 -->|"validation_error_item(error)"| s5
    s5 -. "error.get('type', 'value_error')" .-> s6
    s5 -. "list(error.get(...))" .-> s7
    s5 -. "error.get('loc', (...))" .-> s8
    s5 -. "error.get('msg', 'Request validation failed')" .-> s9
    s5 -. "(…).get('error')" .-> s10
    s5 -. "error.get('ctx')" .-> s11
    s5 -. "getattr (backend/app/schemas/agent…p.py:validation_error_item)(cause, 'code', None)" .-> s12
    click s1 "../modules/routers_agent.md"
    click s3 "../modules/routers_agent.md"
    click s5 "../modules/agent_team_setup.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_agent_team_topology` | `response: Response`, `reader: Annotated[AgentActor \| None, Depends(get_topology_reader)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `topology_key: Annotated[Optional[str], Query()]` | - | `response.headers[...]` | `result` |
| `service.topology` | - | - | - | - |
| `_handle_team_setup_error` | `exc: Exception` | `ValidationError`, `AgentPlanningCommandContext`, `_COMMAND_HEADERS`, `ManifestRuleError`, `status` | `error[...]` | - |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | - | - | - | - |
| `validation_error_item` | `error: Mapping[str, Any]` | - | `item[...]`, `item[...]` | `item` |
| `error.get` | - | - | - | - |
| `list` | - | - | - | - |
| `error.get` | - | - | - | - |
| `error.get` | - | - | - | - |
| `(…).get` | - | - | - | - |
| `error.get` | - | - | - | - |
| `getattr (backend/app/schemas/agent…p.py:validation_error_item)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_agent_team_topology | service.topology | 1099 | `service.topology(reader, topology_key=topology_key)` |
| get_agent_team_topology | _handle_team_setup_error | 1101 | `_handle_team_setup_error(exc)` |
| _handle_team_setup_error | isinstance (backend/app/routers/agent…y:_handle_team_setup_error) | 709 | `isinstance(exc, ValidationError)` |
| _handle_team_setup_error | validation_error_item | 710 | `validation_error_item(error)` |
| validation_error_item | error.get | 150 | `error.get('type', 'value_error')` |
| validation_error_item | list | 151 | `list(error.get(...))` |
| validation_error_item | error.get | 151 | `error.get('loc', (...))` |
| validation_error_item | error.get | 152 | `error.get('msg', 'Request validation failed')` |
| validation_error_item | (…).get | 154 | `(error.get('ctx') or {}).get('error')` |
| validation_error_item | error.get | 154 | `error.get('ctx')` |
| validation_error_item | getattr (backend/app/schemas/agent…p.py:validation_error_item) | 155 | `getattr(cause, 'code', None)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_agent_team_topology` | `service.topology` | 1099 |
| external_call | `_handle_team_setup_error` | `isinstance` | 709 |
| unresolved_call | `validation_error_item` | `error.get` | 150 |
| unresolved_call | `validation_error_item` | `error.get` | 151 |
| unresolved_call | `validation_error_item` | `error.get` | 152 |
| unresolved_call | `validation_error_item` | `(error.get('ctx') or {}).get` | 154 |
| unresolved_call | `validation_error_item` | `error.get` | 154 |
| external_call | `validation_error_item` | `getattr` | 155 |
| step_limit | `get_agent_team_topology` | `first 12 steps` | 0 |

## Behavior

Returns the team's members with actor identity, role, profile, lifecycle, runtime readiness, model binding keys and `runtime_ref`, never credential references, handoffs or acknowledgement payloads. An agent key reads on the status rule (an operator any topology, a PM only its bound one). Without one, people with a workspace role, trusted-local browsers, their paired observers and operators read any topology; a project role alone gets 401. The topology and its status are read inside the internal authority boundary after that admission.
