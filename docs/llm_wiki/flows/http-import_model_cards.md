# import_model_cards

**Entry point:** `import_model_cards` (`http`)
**Source:** [agent_catalog](../modules/agent_catalog.md)
**Modules touched:** [agent_catalog](../modules/agent_catalog.md), [routers_agent_planning](../modules/routers_agent_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as import_model_cards
    participant p1 as _handle_card_error
    participant p2 as _handle_model_error
    participant p3 as _handle_agent_error
    participant p4 as isinstance (backend/app/routers/agent…alog.py:_handle_card_error)
    participant p5 as service.import_cards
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
    p0-->>p5: service.import_cards(actor, data, command=command)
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

Source steps: 4; effect analysis evaluated: 3, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 4 source steps with known totals: observed: 29, emitted: 21, omitted: 8. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `import_model_cards` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `service.import_cards` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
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
    s1["1. import_model_cards"]
    s2["2. service.import_cards"]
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
    s1 -. "service.import_cards(actor, data, command=command)" .-> s2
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
| `import_model_cards` | `data: ModelCardImportRequest`, `actor: CardActor`, `service: CardService`, `command: CardCommand` | - | - | `...` |
| `service.import_cards` | - | - | - | - |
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
| import_model_cards | service.import_cards | 827 | `service.import_cards(actor, data, command=command)` |
| import_model_cards | _handle_card_error | 829 | `_handle_card_error(exc)` |
| _handle_card_error | isinstance (backend/app/routers/agent…alog.py:_handle_card_error) | 772 | `isinstance(exc, ModelCardRefusedError)` |
| _handle_card_error | HTTPException (backend/app/routers/agent…alog.py:_handle_card_error) | 773 | `HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail=exc.detail(...))` |
| _handle_card_error | exc.detail (backend/app/routers/agent…alog.py:_handle_card_error) | 775 | `exc.detail(data not statically known)` |
| _handle_card_error | _handle_model_error | 777 | `_handle_model_error(exc)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 175 | `isinstance(exc, AgentModelConflictError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 176 | `HTTPException(status_code=status.HTTP_409_CONFLICT, detail=exc.detail(...))` |
| _handle_model_error | exc.detail (backend/app/routers/agent…log.py:_handle_model_error) | 178 | `exc.detail(data not statically known)` |
| _handle_model_error | isinstance (backend/app/routers/agent…log.py:_handle_model_error) | 180 | `isinstance(exc, LookupError)` |
| _handle_model_error | HTTPException (backend/app/routers/agent…log.py:_handle_model_error) | 181 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `import_model_cards` | `service.import_cards` | 827 |
| external_call | `_handle_card_error` | `isinstance` | 772 |
| external_call | `_handle_card_error` | `HTTPException` | 773 |
| unresolved_call | `_handle_card_error` | `exc.detail` | 775 |
| external_call | `_handle_model_error` | `isinstance` | 175 |
| external_call | `_handle_model_error` | `HTTPException` | 176 |
| unresolved_call | `_handle_model_error` | `exc.detail` | 178 |
| external_call | `_handle_model_error` | `isinstance` | 180 |
| external_call | `_handle_model_error` | `HTTPException` | 181 |
| step_limit | `import_model_cards` | `first 12 steps` | 0 |

## Behavior

`POST /api/agent/model-cards/import` creates or replaces model cards from a batch and needs the `catalog:write` scope. Each card is validated and judged on its own, so one refusal does not stop the others: invalid cards, keys repeated in the batch, unknown catalog keys or keys already held by another card, an `expected_revision` for a missing card, retired cards and stale revisions are reported as refusals with their index, key and field. A card whose content already matches is reported unchanged and keeps its revision, so repeating a batch is safe. A dry run reports the same outcome and writes nothing; otherwise changed cards advance their revision and one `model_card.import` audit event lists the created and updated keys. Cards are reference material and never feed a routing decision.
