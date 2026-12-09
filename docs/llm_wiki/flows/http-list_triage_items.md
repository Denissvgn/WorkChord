# list_triage_items

**Entry point:** `list_triage_items` (`http`)
**Source:** [routers_triage](../modules/routers_triage.md)
**Modules touched:** [routers_triage](../modules/routers_triage.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as list_triage_items
    participant p1 as service.list_items
    p0-->>p1: service.list_items(active=active, statuses=statuses, q=q, source=source, needs_details=needs_details, labels=labels, limit=limit, offset=offset)
```

> Call sequence diagram shows 1 of 1 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 0, partial: 1, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 10, emitted: 9, omitted: 1. Unavailable totals are excluded.

- Effect collector omitted observations before flow assembly; displayed effects are partial.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `list_triage_items` | `available` | `partial` | `available` | `10` | `9` | `1` |
| `service.list_items` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. list_triage_items"]
    s2["2. service.list_items"]
    s1 -. "service.list_items(active=active, statuses=statuses, q=q, source=source, needs_details=needs_details, labels=labels, limit=limit, offset=offset)" .-> s2
    click s1 "../modules/routers_triage.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `list_triage_items` | `service: Annotated[TriageService, Depends(get_triage_service)]`, `active: Annotated[Optional[bool], Query()]`, `statuses: Annotated[Optional[list[TriageItemStatus]], Query(alias='status')]`, `q: Optional[str]`, `source: Optional[str]`, `needs_details: Optional[bool]`, `labels: Annotated[Optional[list[str]], Query(alias='label', description='Only items holding this label, compared exactly; repeat for several, and an item must hold all of them. Combines with the other filters before limit and offset.')]`, `limit: int` | - | - | `...` |
| `service.list_items` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| list_triage_items | service.list_items | 106 | `service.list_items(active=active, statuses=statuses, q=q, source=source, needs_details=needs_details, labels=labels, limit=limit, offset=offset)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `list_triage_items` | `service.list_items` | 106 |

## Behavior

This flow starts at `list_triage_items` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
