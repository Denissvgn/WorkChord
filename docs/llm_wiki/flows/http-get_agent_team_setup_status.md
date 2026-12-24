# get_agent_team_setup_status

**Entry point:** `get_agent_team_setup_status` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [app_project_access](../modules/app_project_access.md), [not_found](../modules/not_found.md), [refusal_next_steps](../modules/refusal_next_steps.md), and 1 more

**Complete modules touched:**

- [agent_team_setup](../modules/agent_team_setup.md)
- [app_project_access](../modules/app_project_access.md)
- [not_found](../modules/not_found.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [routers_agent](../modules/routers_agent.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_agent_team_setup_status
    participant p1 as _handle_team_setup_error
    participant p2 as with_access_notice
    participant p3 as project_access_notice
    participant p4 as _handle_agent_error
    participant p5 as with_next_step
    participant p6 as next_step_for
    participant p7 as validation_error_item
    participant p8 as is_plain_lookup_error
    participant p9 as _fill
    participant p10 as getattr (backend/app/routers/agent…et_agent_team_setup_status)
    participant p11 as service.status
    participant p12 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p13 as status.model_copy
    participant p14 as exc.errors
    participant p15 as ProjectAccessNotice.model_validate
    participant p16 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p17 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p18 as error.get
    participant p19 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p20 as list
    participant p21 as exc.detail
    participant p22 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p23 as (…).get
    participant p24 as str (backend/app/routers/agent.py:_handle_agent_error)
    p0->>p1: _handle_team_setup_error
    p0->>p2: with_access_notice
    p2->>p3: project_access_notice
    p1->>p4: _handle_agent_error
    p3->>p5: with_next_step
    p5->>p6: next_step_for
    p1->>p7: validation_error_item
    p4->>p8: is_plain_lookup_error
    p6->>p9: _fill
    p0-->>p10: getattr (backend/app/routers/agent…et_agent_team_setup_status)(request.state, 'authority', None)
    p0-->>p11: service.status(actor, topology_key=topology_key)
    p1-->>p12: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p2-->>p13: status.model_copy(update={...})
    p1-->>p14: exc.errors(include_url=False)
    p2-->>p15: ProjectAccessNotice.model_validate(notice)
    p1-->>p12: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p1-->>p16: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p1-->>p17: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p1-->>p16: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p7-->>p18: error.get('type', 'value_error')
    p4-->>p19: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p7-->>p20: list(error.get(...))
    p4-->>p19: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p7-->>p18: error.get('loc', (...))
    p4-->>p21: exc.detail
    p7-->>p18: error.get('msg', 'Request validation failed')
    p4-->>p22: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p7-->>p23: (…).get('error')
    p4-->>p24: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p7-->>p18: error.get('ctx')
```

> Call sequence diagram shows 30 of 71 interactions; 41 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 11 of 41 (30 omitted); unresolved 10 of 19 (9 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 5 | - | external | 4 |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 5 | - | unresolved | 1 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 3 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 23 | - | external | 22 |
| `backend/app/routers/agent.py:_handle_agent_error` | 23 | - | unresolved | 4 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 44 | - | external | 2 |
| `backend/app/refusal_next_steps.py:_fill` | 62 | - | external | 2 |
| `backend/app/refusal_next_steps.py:_fill` | 62 | - | unresolved | 2 |
> Omission summary shows 8 of 11 groups; 3 further groups are not expanded here. Counts above include all omitted interactions.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 12; effect analysis evaluated: 11, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 12 source steps with known totals: observed: 69, emitted: 62, omitted: 7. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_agent_team_setup_status` | `available` | `evaluated` | `available` | `8` | `8` | `0` |
| `service.status` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. get_agent_team_setup_status"]
    s2["2. service.status"]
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
    s1 -. "service.status(actor, topology_key=topology_key)" .-> s2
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
| `get_agent_team_setup_status` | `request: Request`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `topology_key: Annotated[Optional[str], Query()]` | - | `response.headers[...]`, `response.headers[...]` | `result` |
| `service.status` | - | - | - | - |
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
| get_agent_team_setup_status | service.status | 1121 | `service.status(actor, topology_key=topology_key)` |
| get_agent_team_setup_status | _handle_team_setup_error | 1123 | `_handle_team_setup_error(exc)` |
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
| unresolved_call | `get_agent_team_setup_status` | `service.status` | 1121 |
| external_call | `_handle_team_setup_error` | `isinstance` | 709 |
| unresolved_call | `validation_error_item` | `error.get` | 150 |
| unresolved_call | `validation_error_item` | `error.get` | 151 |
| unresolved_call | `validation_error_item` | `error.get` | 152 |
| unresolved_call | `validation_error_item` | `(error.get('ctx') or {}).get` | 154 |
| unresolved_call | `validation_error_item` | `error.get` | 154 |
| external_call | `validation_error_item` | `getattr` | 155 |
| step_limit | `get_agent_team_setup_status` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_agent_team_setup_status` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
