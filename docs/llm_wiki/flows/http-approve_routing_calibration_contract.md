# approve_routing_calibration_contract

**Entry point:** `approve_routing_calibration_contract` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [agent_catalog](../modules/agent_catalog.md), [not_found](../modules/not_found.md), [routers_agent_planning](../modules/routers_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as approve_routing_calibration_contract
    participant p1 as _handle_model_error
    participant p2 as _handle_agent_error
    participant p3 as is_plain_lookup_error
    participant p4 as isinstance (backend/app/routers/agent…log.py:_handle_model_error)
    participant p5 as service.approve
    participant p6 as HTTPException (backend/app/routers/agent…log.py:_handle_model_error)
    participant p7 as exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    participant p8 as str (backend/app/routers/agent…log.py:_handle_model_error)
    participant p9 as isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)
    participant p10 as isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p11 as HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p12 as str (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p13 as exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p0->>p1: _handle_model_error
    p1->>p2: _handle_agent_error
    p1->>p3: is_plain_lookup_error
    p1-->>p4: isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)
    p0-->>p5: service.approve(key, actor, data, command=command)
    p1-->>p6: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p1-->>p7: exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    p1-->>p6: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p1-->>p8: str (backend/app/routers/agent…log.py:_handle_model_error)(exc)
    p3-->>p9: isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, LookupError)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)
    p3-->>p9: isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, NotFoundError)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))
    p2-->>p12: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p13: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p13: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentConflictError)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p2-->>p12: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TriageConflictError)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p2-->>p12: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
    p2-->>p12: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p2-->>p10: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, SourceLinkRefused)
    p2-->>p11: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_400_BAD_REQUEST, detail=exc.detail(...))
```

> Call sequence diagram shows 30 of 38 interactions; 8 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 23 of 29 (6 omitted); unresolved 4 of 5 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 12 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 12 | - | unresolved | 1 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 12 | - | external | 6 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 5; effect analysis evaluated: 4, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 5 source steps with known totals: observed: 33, emitted: 25, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `approve_routing_calibration_contract` | `available` | `evaluated` | `available` | `6` | `6` | `0` |
| `service.approve` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_model_error` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `is_plain_lookup_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_agent_error` | `available` | `partial` | `available` | `17` | `9` | `8` |

```mermaid
flowchart LR
    s1["1. approve_routing_calibration_contract"]
    s2["2. service.approve"]
    s3["3. _handle_model_error"]
    s4["4. isinstance (backend/app/routers/agent…log.py:_handle_model_error)"]
    s5["5. HTTPException (backend/app/routers/agent…log.py:_handle_model_error)"]
    s6["6. exc.detail (backend/app/routers/agent…log.py:_handle_model_error)"]
    s7["7. is_plain_lookup_error"]
    s8["8. isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)"]
    s9["9. isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)"]
    s10["10. HTTPException (backend/app/routers/agent…log.py:_handle_model_error)"]
    s11["11. str (backend/app/routers/agent…log.py:_handle_model_error)"]
    s12["12. _handle_agent_error"]
    s1 -. "service.approve(key, actor, data, command=command)" .-> s2
    s1 -->|"_handle_model_error(exc)"| s3
    s3 -. "isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)" .-> s4
    s3 -. "HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s5
    s3 -. "exc.detail (backend/app/routers/agent…log.py:_handle_model_error)(data not statically known)" .-> s6
    s3 -->|"is_plain_lookup_error(exc)"| s7
    s7 -. "isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, LookupError)" .-> s8
    s7 -. "isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, NotFoundError)" .-> s9
    s3 -. "HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s10
    s3 -. "str (backend/app/routers/agent…log.py:_handle_model_error)(exc)" .-> s11
    s3 -->|"_handle_agent_error(exc)"| s12
    click s1 "../modules/agent_catalog.md"
    click s3 "../modules/agent_catalog.md"
    click s7 "../modules/not_found.md"
    click s12 "../modules/routers_agent_planning.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `approve_routing_calibration_contract` | `key: str`, `data: RoutingCalibrationContractApprove`, `actor: Annotated[AgentActor, Depends(get_model_catalog_principal)]`, `service: Annotated[RoutingCalibrationContractService, Depends(get_routing_calibration_contract_service)]`, `command: Annotated[AgentPlanningCommandContext, Depends(get_agent_planning_command_context)]` | - | - | `...` |
| `service.approve` | - | - | - | - |
| `_handle_model_error` | `exc: Exception` | `AgentModelConflictError`, `status`, `status` | - | - |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `is_plain_lookup_error` | `exc: BaseException` | `NotFoundError` | - | `...` |
| `isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)` | - | - | - | - |
| `isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `str (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `_handle_agent_error` | `exc: Exception` | `AgentPermissionError`, `status`, `AgentRoutingConflictError`, `status`, `TaskVersionConflictError`, `status`, `AgentConflictError`, `status` | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| approve_routing_calibration_contract | service.approve | 794 | `service.approve(key, actor, data, command=command)` |
| approve_routing_calibration_contract | _handle_model_error | 796 | `_handle_model_error(exc)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 200 | `isinstance(exc, AgentModelConflictError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 201 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_model_error | exc.detail (backend/app/routers/agent…log.py:_handle_model_error) | 203 | `exc.detail(data not statically known)` |
| _handle_model_error | is_plain_lookup_error | 205 | `is_plain_lookup_error(exc)` |
| is_plain_lookup_error | isinstance (backend/app/utils/not_found.py:is_plain_lookup_error) | 22 | `isinstance(exc, LookupError)` |
| is_plain_lookup_error | isinstance (backend/app/utils/not_found.py:is_plain_lookup_error) | 22 | `isinstance(exc, NotFoundError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 206 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _handle_model_error | str (backend/app/routers/agent…log.py:_handle_model_error) | 210 | `str(exc)` |
| _handle_model_error | _handle_agent_error | 213 | `_handle_agent_error(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `approve_routing_calibration_contract` | `service.approve` | 794 |
| external_call | `_handle_model_error` | `isinstance` | 200 |
| external_call | `_handle_model_error` | `HTTPException` | 201 |
| unresolved_call | `_handle_model_error` | `exc.detail` | 203 |
| external_call | `is_plain_lookup_error` | `isinstance` | 22 |
| external_call | `_handle_model_error` | `HTTPException` | 206 |
| step_limit | `approve_routing_calibration_contract` | `first 12 steps` | 0 |

## Behavior

Approves the submitted terms of a contract. The approval must name the current revision and the terms digest, and must be given as the contract's declared approver; a different digest, approver or revision is refused, as is a contract that is already approved. Keys retired since submission make the terms unenforceable and block approval. The approver's authenticated identity is recorded. Routing consumes no performance history: it only reports whether an approved contract exists.
