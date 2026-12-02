# create_github_status_automation_rule

**Entry point:** `create_github_status_automation_rule` (`http`)
**Source:** [routers_github](../modules/routers_github.md)
**Modules touched:** [routers_github](../modules/routers_github.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_github_status_automation_rule
    participant p1 as GitHubStatusAutomationRuleCreate.model_validate
    participant p2 as service.create_rule
    participant p3 as HTTPException
    participant p4 as str
    p0-->>p1: GitHubStatusAutomationRuleCreate.model_validate(raw_data)
    p0-->>p2: service.create_rule(data)
    p0-->>p3: HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))
    p0-->>p4: str(exc)
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 1; effect analysis evaluated: 1, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 4, emitted: 4, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. create_github_status_automation_rule"]
    s2["2. GitHubStatusAutomationRuleCreate.model_validate"]
    s3["3. service.create_rule"]
    s4["4. HTTPException"]
    s5["5. str"]
    s1 -. "GitHubStatusAutomationRuleCreate.model_validate(raw_data)" .-> s2
    s1 -. "service.create_rule(data)" .-> s3
    s1 -. "HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))" .-> s4
    s1 -. "str(exc)" .-> s5
    click s1 "../modules/routers_github.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_github_status_automation_rule` | `raw_data: Annotated[dict, Body(...)]`, `service: Annotated[GitHubStatusAutomationService, Depends(get_github_status_automation_service)]` | `status` | - | `...` |
| `GitHubStatusAutomationRuleCreate.model_validate` | - | - | - | - |
| `service.create_rule` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_github_status_automation_rule | GitHubStatusAutomationRuleCreate.model_validate | 120 | `GitHubStatusAutomationRuleCreate.model_validate(raw_data)` |
| create_github_status_automation_rule | service.create_rule | 121 | `service.create_rule(data)` |
| create_github_status_automation_rule | HTTPException | 123 | `HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(...))` |
| create_github_status_automation_rule | str | 125 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_github_status_automation_rule` | `GitHubStatusAutomationRuleCreate.model_validate` | 120 |
| unresolved_call | `create_github_status_automation_rule` | `service.create_rule` | 121 |
| external_call | `create_github_status_automation_rule` | `HTTPException` | 123 |

## Behavior

This flow starts at `create_github_status_automation_rule` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
