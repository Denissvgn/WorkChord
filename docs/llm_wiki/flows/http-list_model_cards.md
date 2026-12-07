# list_model_cards

**Entry point:** `list_model_cards` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [agent_catalog](../modules/agent_catalog.md), [routers_agent_planning](../modules/routers_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_model_cards
    participant p1 as _handle_card_error
    participant p2 as _handle_model_error
    participant p3 as _handle_agent_error
    participant p4 as isinstance (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p5 as service.list_cards
    participant p6 as HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p7 as exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p8 as isinstance (backend/app/routers/agent…log.py:_handle_model_error)
    participant p9 as HTTPException (backend/app/routers/agent…log.py:_handle_model_error)
    participant p10 as exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    participant p11 as str (backend/app/routers/agent…log.py:_handle_model_error)
    participant p12 as isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p13 as HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p14 as str (backend/app/routers/agent…ing.py:_handle_agent_error)
    participant p15 as exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p0->>p1: _handle_card_error
    p1->>p2: _handle_model_error
    p2->>p3: _handle_agent_error
    p1-->>p4: isinstance (backend/app/routers/agent…alog.py:_handle_card_error)(exc, ModelCardRefusedError)
    p0-->>p5: service.list_cards(…)
    p1-->>p6: HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))
    p1-->>p7: exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)
    p2-->>p8: isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)
    p2-->>p9: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p2-->>p10: exc.detail (backend/app/routers/agent…log.py:_handle_model_error)
    p2-->>p8: isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, LookupError)
    p2-->>p9: HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p2-->>p11: str (backend/app/routers/agent…log.py:_handle_model_error)(exc)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentPermissionError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_403_FORBIDDEN, detail=str(...))
    p3-->>p14: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentRoutingConflictError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p15: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TaskVersionConflictError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))
    p3-->>p15: exc.detail (backend/app/routers/agent…ing.py:_handle_agent_error)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, AgentConflictError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p3-->>p14: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, TriageConflictError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_409_CONFLICT, detail=str(...))
    p3-->>p14: str (backend/app/routers/agent…ing.py:_handle_agent_error)(exc)
    p3-->>p12: isinstance (backend/app/routers/agent…ing.py:_handle_agent_error)(exc, LookupError)
    p3-->>p13: HTTPException (backend/app/routers/agent…ing.py:_handle_agent_error)(status_code=status.HTTP_404_NOT_FOUND, detail=str(...))
```

> Call sequence diagram shows 30 of 40 interactions; 10 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 22 of 31 (9 omitted); unresolved 5 of 6 (1 omitted). These counts cover the captured static trace.

Omitted captured detail, grouped by actual caller occurrence and target module:

| Caller | Parent step | Target module | Kind | Omitted interactions |
| --- | --- | --- | --- | --- |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 14 | - | external | 9 |
| `backend/app/routers/agent_planning.py:_handle_agent_error` | 14 | - | unresolved | 1 |
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 4; effect analysis evaluated: 2, partial: 2, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 34, emitted: 25, omitted: 9. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_model_cards` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `service.list_cards` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_card_error` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `isinstance (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `_handle_model_error` | `available` | `evaluated` | `available` | `4` | `4` | `0` |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_model_cards"]
    s2["2. service.list_cards"]
    s3["3. _handle_card_error"]
    s4["4. isinstance (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s5["5. HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s6["6. exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)"]
    s7["7. _handle_model_error"]
    s8["8. isinstance (backend/app/routers/agent…log.py:_handle_model_error)"]
    s9["9. HTTPException (backend/app/routers/agent…log.py:_handle_model_error)"]
    s10["10. exc.detail (backend/app/routers/agent…log.py:_handle_model_error)"]
    s11["11. isinstance (backend/app/routers/agent…log.py:_handle_model_error)"]
    s12["12. HTTPException (backend/app/routers/agent…log.py:_handle_model_error)"]
    s1 -. "service.list_cards(…)" .-> s2
    s1 -->|"_handle_card_error(exc)"| s3
    s3 -. "isinstance (backend/app/routers/agent…alog.py:_handle_card_error)(exc, ModelCardRefusedError)" .-> s4
    s3 -. "HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))" .-> s5
    s3 -. "exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)(data not statically known)" .-> s6
    s3 -->|"_handle_model_error(exc)"| s7
    s7 -. "isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, AgentModelConflictError)" .-> s8
    s7 -. "HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))" .-> s9
    s7 -. "exc.detail (backend/app/routers/agent…log.py:_handle_model_error)(data not statically known)" .-> s10
    s7 -. "isinstance (backend/app/routers/agent…log.py:_handle_model_error)(exc, LookupError)" .-> s11
    s7 -. "HTTPException (backend/app/routers/agent…log.py:_handle_model_error)(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s12
    click s1 "../modules/agent_catalog.md"
    click s3 "../modules/agent_catalog.md"
    click s7 "../modules/agent_catalog.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_model_cards` | `actor: CardActor`, `service: CardService`, `provider: Annotated[str \| None, Query(max_length=120)]`, `domain: Annotated[str \| None, Query(max_length=80)]`, `modality: Annotated[str \| None, Query(max_length=120)]`, `max_input_price: Annotated[Decimal \| None, Query(ge=0, max_digits=24, decimal_places=12)]`, `max_output_price: Annotated[Decimal \| None, Query(ge=0, max_digits=24, decimal_places=12)]`, `catalog_key: Annotated[str \| None, Query(max_length=120)]` | - | - | `...` |
| `service.list_cards` | - | - | - | - |
| `_handle_card_error` | `exc: Exception` | `ModelCardRefusedError`, `status` | - | - |
| `isinstance (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `exc.detail (backend/app/routers/agent…alog.py:_handle_card_error)` | - | - | - | - |
| `_handle_model_error` | `exc: Exception` | `AgentModelConflictError`, `status`, `status` | - | - |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `exc.detail (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `isinstance (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |
| `HTTPException (backend/app/routers/agent…log.py:_handle_model_error)` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_model_cards | service.list_cards | 793 | `service.list_cards(actor, provider=provider, domain=domain, modality=modality, max_input_price=max_input_price, max_output_price=max_output_price, catalog_key=catalog_key, include_retired=include_retired)` |
| list_model_cards | _handle_card_error | 804 | `_handle_card_error(exc)` |
| _handle_card_error | isinstance (backend/app/routers/agent…alog.py:_handle_card_error) | 765 | `isinstance(exc, ModelCardRefusedError)` |
| _handle_card_error | HTTPException (backend/app/routers/agent…alog.py:_handle_card_error) | 766 | `HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))` |
| _handle_card_error | exc.detail (backend/app/routers/agent…alog.py:_handle_card_error) | 768 | `exc.detail(data not statically known)` |
| _handle_card_error | _handle_model_error | 770 | `_handle_model_error(exc)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 168 | `isinstance(exc, AgentModelConflictError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 169 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_model_error | exc.detail (backend/app/routers/agent…log.py:_handle_model_error) | 171 | `exc.detail(data not statically known)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 173 | `isinstance(exc, LookupError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 174 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_model_cards` | `service.list_cards` | 793 |
| external_call | `_handle_card_error` | `isinstance` | 765 |
| external_call | `_handle_card_error` | `HTTPException` | 766 |
| unresolved_call | `_handle_card_error` | `exc.detail` | 768 |
| external_call | `_handle_model_error` | `isinstance` | 168 |
| external_call | `_handle_model_error` | `HTTPException` | 169 |
| unresolved_call | `_handle_model_error` | `exc.detail` | 171 |
| external_call | `_handle_model_error` | `isinstance` | 173 |
| external_call | `_handle_model_error` | `HTTPException` | 174 |
| step_limit | `list_model_cards` | `first 12 steps` | 0 |

## Behavior

This flow starts at `list_model_cards` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
