# get_team_members

**Entry point:** `get_team_members` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [routers_team](../modules/routers_team.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_team_members
    participant p1 as service.get_by_iteration
    participant p2 as service.attach_active_adjustments
    p0-->>p1: service.get_by_iteration(iteration_id)
    p0-->>p2: service.attach_active_adjustments(members)
```

> Call sequence diagram shows 2 of 2 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 0 of 0 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 3, emitted: 3, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. get_team_members"]
    s2["2. service.get_by_iteration"]
    s3["3. service.attach_active_adjustments"]
    s1 -. "service.get_by_iteration(iteration_id)" .-> s2
    s1 -. "service.attach_active_adjustments(members)" .-> s3
    click s1 "../modules/routers_team.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_team_members` | `iteration_id: int`, `service: Annotated[TeamService, Depends(get_team_service)]` | - | - | `members` |
| `service.get_by_iteration` | - | - | - | - |
| `service.attach_active_adjustments` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_team_members | service.get_by_iteration | 44 | `service.get_by_iteration(iteration_id)` |
| get_team_members | service.attach_active_adjustments | 45 | `service.attach_active_adjustments(members)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_team_members` | `service.get_by_iteration` | 44 |
| unresolved_call | `get_team_members` | `service.attach_active_adjustments` | 45 |

## Behavior

This flow starts at `get_team_members` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
