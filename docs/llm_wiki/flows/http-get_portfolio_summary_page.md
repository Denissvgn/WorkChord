# get_portfolio_summary_page

**Entry point:** `get_portfolio_summary_page` (`http`)
**Source:** [projects](../modules/projects.md)
**Modules touched:** [projects](../modules/projects.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_portfolio_summary_page
    participant p1 as service.portfolio_page
    p0-->>p1: service.portfolio_page(limit=limit, after_id=after_id, upper_id=upper_id)
```

> Call sequence diagram shows 1 of 1 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 5, emitted: 5, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. get_portfolio_summary_page"]
    s2["2. service.portfolio_page"]
    s1 -. "service.portfolio_page(limit=limit, after_id=after_id, upper_id=upper_id)" .-> s2
    click s1 "../modules/projects.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_portfolio_summary_page` | `service: Annotated[ProjectService, Depends(get_project_service)]`, `limit: int`, `after_id: int`, `upper_id: int \| None` | - | - | `...` |
| `service.portfolio_page` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_portfolio_summary_page | service.portfolio_page | 100 | `service.portfolio_page(limit=limit, after_id=after_id, upper_id=upper_id)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_portfolio_summary_page` | `service.portfolio_page` | 100 |

## Behavior

This flow starts at `get_portfolio_summary_page` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
