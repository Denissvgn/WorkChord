# acknowledge_agent_team_runtime_identity_change

**Entry point:** `acknowledge_agent_team_runtime_identity_change` (`http`)
**Source:** [routers_agent](../modules/routers_agent.md)
**Modules touched:** [agent_team_setup](../modules/agent_team_setup.md), [not_found](../modules/not_found.md), [routers_agent](../modules/routers_agent.md), [schemas_agent_planning](../modules/schemas_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as acknowledge_agent_team_runtime_identity_change
    participant p1 as _handle_team_setup_error
    participant p2 as AgentPlanningCommandContext
    participant p3 as _handle_agent_error
    participant p4 as validation_error_item
    participant p5 as is_plain_lookup_error
    participant p6 as isinstance (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p7 as service.acknowledge_runtime_identity_change
    participant p8 as exc.errors
    participant p9 as str (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p10 as HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)
    participant p11 as error.get
    participant p12 as isinstance (backend/app/routers/agent.py:_handle_agent_error)
    participant p13 as list
    participant p14 as exc.detail
    participant p15 as getattr (backend/app/routers/agent.py:_handle_agent_error)
    participant p16 as (…).get
    participant p17 as str (backend/app/routers/agent.py:_handle_agent_error)
    participant p18 as getattr (backend/app/schemas/agent…p.py:validation_error_item)
    participant p19 as HTTPException (backend/app/routers/agent.py:_handle_agent_error)
    participant p20 as isinstance (backend/app/schemas/agent…p.py:validation_error_item)
    participant p21 as (…).items
    p0->>p1: _handle_team_setup_error
    p0->>p2: AgentPlanningCommandContext
    p1->>p3: _handle_agent_error
    p1->>p4: validation_error_item
    p3->>p5: is_plain_lookup_error
    p1-->>p6: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)
    p0-->>p7: service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)
    p1-->>p8: exc.errors(include_url=False)
    p1-->>p6: isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ManifestRuleError)
    p1-->>p9: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p1-->>p10: HTTPException (backend/app/routers/agent…y:_handle_team_setup_error)(status_code=status.HTTP_400_BAD_REQUEST, detail={...})
    p1-->>p9: str (backend/app/routers/agent…y:_handle_team_setup_error)(exc)
    p4-->>p11: error.get('type', 'value_error')
    p3-->>p12: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentPermissionError)
    p4-->>p13: list(error.get(...))
    p3-->>p12: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentTeamSetupPermissionError)
    p4-->>p11: error.get('loc', (...))
    p3-->>p14: exc.detail
    p4-->>p11: error.get('msg', 'Request validation failed')
    p3-->>p15: getattr (backend/app/routers/agent.py:_handle_agent_error)(exc, 'code', 'agent_permission_denied')
    p4-->>p16: (…).get('error')
    p3-->>p17: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p11: error.get('ctx')
    p3-->>p17: str (backend/app/routers/agent.py:_handle_agent_error)(exc)
    p4-->>p18: getattr (backend/app/schemas/agent…p.py:validation_error_item)(cause, 'code', None)
    p3-->>p19: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=detail)
    p4-->>p20: isinstance (backend/app/schemas/agent…p.py:validation_error_item)(code, str)
    p3-->>p12: isinstance (backend/app/routers/agent.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p4-->>p21: (…).items
    p3-->>p19: HTTPException (backend/app/routers/agent.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
```

> Call sequence diagram shows 30 of 57 interactions; 27 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 16 of 38 (22 omitted); unresolved 9 of 13 (4 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/schemas/agent_team_setup.py:validation_error_item` | 6 | - | external | 2 |
| `backend/app/routers/agent.py:_handle_team_setup_error` | 4 | [backend/app/schemas/agent_team_setup.py](../modules/agent_team_setup.md) | internal | 1 |
| `backend/app/routers/agent.py:_handle_agent_error` | 24 | - | unresolved | 4 |
| `backend/app/routers/agent.py:_handle_agent_error` | 24 | - | external | 18 |
| `backend/app/utils/not_found.py:is_plain_lookup_error` | 45 | - | external | 2 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 7; effect analysis evaluated: 5, partial: 1, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 45, emitted: 38, omitted: 7. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector omitted observations before flow assembly; displayed effects are partial.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `acknowledge_agent_team_runtime_identity_change` | `available` | `evaluated` | `available` | `10` | `10` | `0` |
| `AgentPlanningCommandContext` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `service.acknowledge_runtime_identity_change` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_team_setup_error` | `available` | `evaluated` | `available` | `7` | `7` | `0` |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `validation_error_item` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `list` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `(…).get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `error.get` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. acknowledge_agent_team_runtime_identity_change"]
    s2["2. AgentPlanningCommandContext"]
    s3["3. service.acknowledge_runtime_identity_change"]
    s4["4. _handle_team_setup_error"]
    s5["5. isinstance (backend/app/routers/agent…y:_handle_team_setup_error)"]
    s6["6. validation_error_item"]
    s7["7. error.get"]
    s8["8. list"]
    s9["9. error.get"]
    s10["10. error.get"]
    s11["11. (…).get"]
    s12["12. error.get"]
    s1 -->|"AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)"| s2
    s1 -. "service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)" .-> s3
    s1 -->|"_handle_team_setup_error(exc)"| s4
    s4 -. "isinstance (backend/app/routers/agent…y:_handle_team_setup_error)(exc, ValidationError)" .-> s5
    s4 -->|"validation_error_item(error)"| s6
    s6 -. "error.get('type', 'value_error')" .-> s7
    s6 -. "list(error.get(...))" .-> s8
    s6 -. "error.get('loc', (...))" .-> s9
    s6 -. "error.get('msg', 'Request validation failed')" .-> s10
    s6 -. "(…).get('error')" .-> s11
    s6 -. "error.get('ctx')" .-> s12
    click s1 "../modules/routers_agent.md"
    click s2 "../modules/schemas_agent_planning.md"
    click s4 "../modules/routers_agent.md"
    click s6 "../modules/agent_team_setup.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `acknowledge_agent_team_runtime_identity_change` | `actor_key: str`, `data: AgentTeamRuntimeIdentityChangeAcknowledgement`, `response: Response`, `actor: Annotated[AgentActor, Depends(get_agent_admin_actor)]`, `service: Annotated[AgentTeamSetupService, Depends(get_agent_team_setup_service)]`, `idempotency_key: Annotated[str, Header(alias='Idempotency-Key')]`, `rationale: Annotated[str, Header(alias='X-Agent-Rationale')]`, `correlation_id: Annotated[str, Header(alias='X-Correlation-ID')]` | - | `response.headers[...]` | `result` |
| `AgentPlanningCommandContext` | - | - | - | - |
| `service.acknowledge_runtime_identity_change` | - | - | - | - |
| `_handle_team_setup_error` | `exc: Exception` | `ValidationError`, `AgentPlanningCommandContext`, `_COMMAND_HEADERS`, `ManifestRuleError`, `status` | `error[...]` | - |
| `isinstance (backend/app/routers/agent…y:_handle_team_setup_error)` | - | - | - | - |
| `validation_error_item` | `error: Mapping[str, Any]` | - | `item[...]`, `item[...]` | `item` |
| `error.get` | - | - | - | - |
| `list` | - | - | - | - |
| `error.get` | - | - | - | - |
| `error.get` | - | - | - | - |
| `(…).get` | - | - | - | - |
| `error.get` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| acknowledge_agent_team_runtime_identity_change | AgentPlanningCommandContext | 1171 | `AgentPlanningCommandContext(idempotency_key=idempotency_key, rationale=rationale, correlation_id=correlation_id)` |
| acknowledge_agent_team_runtime_identity_change | service.acknowledge_runtime_identity_change | 1176 | `service.acknowledge_runtime_identity_change(actor, actor_key, data, command=command)` |
| acknowledge_agent_team_runtime_identity_change | _handle_team_setup_error | 1180 | `_handle_team_setup_error(exc)` |
| _handle_team_setup_error | isinstance (backend/app/routers/agent…y:_handle_team_setup_error) | 709 | `isinstance(exc, ValidationError)` |
| _handle_team_setup_error | validation_error_item | 710 | `validation_error_item(error)` |
| validation_error_item | error.get | 150 | `error.get('type', 'value_error')` |
| validation_error_item | list | 151 | `list(error.get(...))` |
| validation_error_item | error.get | 151 | `error.get('loc', (...))` |
| validation_error_item | error.get | 152 | `error.get('msg', 'Request validation failed')` |
| validation_error_item | (…).get | 154 | `(error.get('ctx') or {}).get('error')` |
| validation_error_item | error.get | 154 | `error.get('ctx')` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `acknowledge_agent_team_runtime_identity_change` | `service.acknowledge_runtime_identity_change` | 1176 |
| external_call | `_handle_team_setup_error` | `isinstance` | 709 |
| unresolved_call | `validation_error_item` | `error.get` | 150 |
| unresolved_call | `validation_error_item` | `error.get` | 151 |
| unresolved_call | `validation_error_item` | `error.get` | 152 |
| unresolved_call | `validation_error_item` | `(error.get('ctx') or {}).get` | 154 |
| unresolved_call | `validation_error_item` | `error.get` | 154 |
| step_limit | `acknowledge_agent_team_runtime_identity_change` | `first 12 steps` | 0 |

## Behavior

This flow starts at `acknowledge_agent_team_runtime_identity_change` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
