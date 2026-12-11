# get_team_member

**Entry point:** `get_team_member` (`http`)
**Source:** [routers_team](../modules/routers_team.md)
**Modules touched:** [routers_team](../modules/routers_team.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_team_member
    participant p1 as service.get_by_id
    participant p2 as HTTPException
    participant p3 as service.attach_active_adjustments
    p0-->>p1: service.get_by_id(member_id)
    p0-->>p2: HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)
    p0-->>p3: service.attach_active_adjustments([...])
```

> Call sequence diagram shows 3 of 3 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 4, emitted: 4, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. get_team_member"]
    s2["2. service.get_by_id"]
    s3["3. HTTPException"]
    s4["4. service.attach_active_adjustments"]
    s1 -. "service.get_by_id(member_id)" .-> s2
    s1 -. "HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)" .-> s3
    s1 -. "service.attach_active_adjustments([...])" .-> s4
    click s1 "../modules/routers_team.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_team_member` | `member_id: int`, `service: Annotated[TeamService, Depends(get_team_service)]` | `status` | - | `member` |
| `service.get_by_id` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `service.attach_active_adjustments` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_team_member | service.get_by_id | 379 | `service.get_by_id(member_id)` |
| get_team_member | HTTPException | 381 | `HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=...)` |
| get_team_member | service.attach_active_adjustments | 385 | `service.attach_active_adjustments([...])` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_team_member` | `service.get_by_id` | 379 |
| external_call | `get_team_member` | `HTTPException` | 381 |
| unresolved_call | `get_team_member` | `service.attach_active_adjustments` | 385 |

## Behavior

This flow starts at `get_team_member` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
