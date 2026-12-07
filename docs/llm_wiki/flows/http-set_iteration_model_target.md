# set_iteration_model_target

**Entry point:** `set_iteration_model_target` (`http`)
**Source:** [iterations](../modules/iterations.md)
**Modules touched:** [iterations](../modules/iterations.md), [quota_planning](../modules/quota_planning.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as set_iteration_model_target
    participant p1 as IterationModelTargetService(…).set
    participant p2 as IterationModelTargetService
    participant p3 as _target_not_found
    participant p4 as HTTPException
    participant p5 as str
    p0-->>p1: IterationModelTargetService(…).set(iteration_id, catalog_key, data)
    p0->>p2: IterationModelTargetService
    p0->>p3: _target_not_found
    p3-->>p4: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})
    p3-->>p5: str(exc)
```

> Call sequence diagram shows 5 of 5 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 3; effect analysis evaluated: 2, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 8, emitted: 8, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `set_iteration_model_target` | `available` | `evaluated` | `available` | `5` | `5` | `0` |
| `IterationModelTargetService(…).set` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `IterationModelTargetService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `_target_not_found` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. set_iteration_model_target"]
    s2["2. IterationModelTargetService(…).set"]
    s3["3. IterationModelTargetService"]
    s4["4. _target_not_found"]
    s5["5. HTTPException"]
    s6["6. str"]
    s1 -. "IterationModelTargetService(…).set(iteration_id, catalog_key, data)" .-> s2
    s1 -->|"IterationModelTargetService(db)"| s3
    s1 -->|"_target_not_found(exc)"| s4
    s4 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})" .-> s5
    s4 -. "str(exc)" .-> s6
    click s1 "../modules/iterations.md"
    click s3 "../modules/quota_planning.md"
    click s4 "../modules/iterations.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `set_iteration_model_target` | `iteration_id: int`, `catalog_key: str`, `data: IterationModelTargetUpdate`, `db: Annotated[AsyncSession, Depends(get_db, scope='function')]` | - | - | `...` |
| `IterationModelTargetService(…).set` | - | - | - | - |
| `IterationModelTargetService` | - | - | - | - |
| `_target_not_found` | `exc: LookupError` | `status` | - | `HTTPException(...)` |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| set_iteration_model_target | IterationModelTargetService(…).set | 284 | `IterationModelTargetService(db).set(iteration_id, catalog_key, data)` |
| set_iteration_model_target | IterationModelTargetService | 284 | `IterationModelTargetService(db)` |
| set_iteration_model_target | _target_not_found | 286 | `_target_not_found(exc)` |
| _target_not_found | HTTPException | 251 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail={...})` |
| _target_not_found | str | 252 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| external_call | `_target_not_found` | `HTTPException` | 251 |

## Behavior

This flow starts at `set_iteration_model_target` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
