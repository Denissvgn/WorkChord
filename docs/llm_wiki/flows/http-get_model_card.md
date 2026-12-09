# get_model_card

**Entry point:** `get_model_card` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [agent_catalog](../modules/agent_catalog.md), [not_found](../modules/not_found.md), [routers_agent_planning](../modules/routers_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_model_card
    participant p1 as _handle_card_error
    participant p2 as _handle_model_error
    participant p3 as _handle_agent_error
    participant p4 as is_plain_lookup_error
    participant p5 as isinstance (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p6 as service.get_card
    participant p7 as card_key.strip().lower
    participant p8 as card_key.strip
    participant p9 as HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p10 as exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p11 as isinstance (backend/app/routers/agent…log.py:_handle_model_error)
    participant p12 as HTTPException (backend/app/routers/agent…log.py:_handle_model_error)
    participant p13 as exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    participant p14 as str (backend/app/routers/agent…log.py:_handle_model_error)
    participant p15 as isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)
    participant p16 as isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p17 as HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p18 as str (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p19 as exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p0->>p1: _handle_card_error
    p1->>p2: _handle_model_error
    p2->>p3: _handle_agent_error
    p2->>p4: is_plain_lookup_error
    p1-->>p5: isinstance (backend/app/routers/agent…alog.py:_handle_card_error)(exc, ModelCardRefusedError)
    p0-->>p6: service.get_card(actor, ...)
    p0-->>p7: card_key.strip().lower
    p0-->>p8: card_key.strip
    p1-->>p9: HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))
    p1-->>p10: exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)
    p2-->>p11: isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)
    p2-->>p12: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p13: exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    p2-->>p12: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p2-->>p14: str (backend/app/routers/agent…log.py:_handle_model_error)(exc)
    p4-->>p15: isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, LookupError)
    p3-->>p16: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)
    p4-->>p15: isinstance (backend/app/utils/not_found.py:is_plain_lookup_error)(exc, NotFoundError)
    p3-->>p17: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))
    p3-->>p18: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p3-->>p16: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p3-->>p17: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p19: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p3-->>p16: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p3-->>p17: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p19: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p3-->>p16: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentConflictError)
    p3-->>p17: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p3-->>p18: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p3-->>p16: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TriageConflictError)
```

> Call sequence diagram shows 30 of 44 interactions; 14 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 19 of 31 (12 omitted); unresolved 7 of 8 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 18 | - | external | 12 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 18 | [backend/app/utils/not_found.py](../modules/not_found.md) | internal | 1 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 18 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 6; effect analysis evaluated: 5, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 6 source steps with known totals: observed: 34, emitted: 26, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `get_model_card` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `service.get_card` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `card_key.strip().lower` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `card_key.strip` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_card_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_model_error` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. get_model_card"]
    s2["2. service.get_card"]
    s3["3. card_key.strip().lower"]
    s4["4. card_key.strip"]
    s5["5. _handle_card_error"]
    s6["6. isinstance (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s7["7. HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s8["8. exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s9["9. _handle_model_error"]
    s10["10. isinstance (backend/app/routers/agent…log.py:_handle_model_error)"]
    s11["11. HTTPException (backend/app/routers/agent…log.py:_handle_model_error)"]
    s12["12. exc.detail (backend/app/routers/agent…log.py:_handle_model_error)"]
    s1 -. "service.get_card(actor, ...)" .-> s2
    s1 -. "card_key.strip().lower(data not statically known)" .-> s3
    s1 -. "card_key.strip(data not statically known)" .-> s4
    s1 -->|"_handle_card_error(exc)"| s5
    s5 -. "isinstance (backend/app/routers/agent…alog.py:_handle_card_error)(exc, ModelCardRefusedError)" .-> s6
    s5 -. "HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))" .-> s7
    s5 -. "exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)(data not statically known)" .-> s8
    s5 -->|"_handle_model_error(exc)"| s9
    s9 -. "isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)" .-> s10
    s9 -. "HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s11
    s9 -. "exc.detail (backend/app/routers/agent…log.py:_handle_model_error)(data not statically known)" .-> s12
    click s1 "../modules/agent_catalog.md"
    click s5 "../modules/agent_catalog.md"
    click s9 "../modules/agent_catalog.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_model_card` | `card_key: str`, `actor: CardActor`, `service: CardService` | - | - | `...` |
| `service.get_card` | - | - | - | - |
| `card_key.strip().lower` | - | - | - | - |
| `card_key.strip` | - | - | - | - |
| `_handle_card_error` | `exc: Exception` | `ModelCardRefusedError`, `status` | - | - |
| `isinstance (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `_handle_model_error` | `exc: Exception` | `AgentModelConflictError`, `status`, `status` | - | - |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_model_card | service.get_card | 876 | `service.get_card(actor, ...)` |
| get_model_card | card_key.strip().lower | 876 | `card_key.strip().lower(data not statically known)` |
| get_model_card | card_key.strip | 876 | `card_key.strip(data not statically known)` |
| get_model_card | _handle_card_error | 878 | `_handle_card_error(exc)` |
| _handle_card_error | isinstance (backend/app/routers/agent…alog.py:_handle_card_error) | 810 | `isinstance(exc, ModelCardRefusedError)` |
| _handle_card_error | HTTPException (backend/app/routers/agent…alog.py:_handle_card_error) | 811 | `HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))` |
| _handle_card_error | exc.detail (backend/app/routers/agent…alog.py:_handle_card_error) | 813 | `exc.detail(data not statically known)` |
| _handle_card_error | _handle_model_error | 815 | `_handle_model_error(exc)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 200 | `isinstance(exc, AgentModelConflictError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 201 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_model_error | exc.detail (backend/app/routers/agent…log.py:_handle_model_error) | 203 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_model_card` | `service.get_card` | 876 |
| unresolved_call | `get_model_card` | `card_key.strip().lower` | 876 |
| unresolved_call | `get_model_card` | `card_key.strip` | 876 |
| external_call | `_handle_card_error` | `isinstance` | 810 |
| external_call | `_handle_card_error` | `HTTPException` | 811 |
| unresolved_call | `_handle_card_error` | `exc.detail` | 813 |
| external_call | `_handle_model_error` | `isinstance` | 200 |
| external_call | `_handle_model_error` | `HTTPException` | 201 |
| unresolved_call | `_handle_model_error` | `exc.detail` | 203 |
| step_limit | `get_model_card` | `first 12 steps` | 0 |

## Behavior

This flow starts at `get_model_card` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
