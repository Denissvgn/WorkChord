# get_project_release_by_version

**Entry point:** `get_project_release_by_version` (`http`)
**Source:** [projects](../modules/projects.md)
**Modules touched:** [projects](../modules/projects.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as get_project_release_by_version
    participant p1 as service.find_eligible_by_version
    participant p2 as _release_refusal
    participant p3 as HTTPException
    participant p4 as exc.detail
    p0-->>p1: service.find_eligible_by_version(project_id, version)
    p0->>p2: _release_refusal
    p2-->>p3: HTTPException(status_code=exc.status, detail=exc.detail(...))
    p2-->>p4: exc.detail
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 1 of 1 (0 omitted); unresolved 2 of 2 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 7, emitted: 7, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. get_project_release_by_version"]
    s2["2. service.find_eligible_by_version"]
    s3["3. _release_refusal"]
    s4["4. HTTPException"]
    s5["5. exc.detail"]
    s1 -. "service.find_eligible_by_version(project_id, version)" .-> s2
    s1 -->|"_release_refusal(exc)"| s3
    s3 -. "HTTPException(status_code=exc.status, detail=exc.detail(...))" .-> s4
    s3 -. "exc.detail(data not statically known)" .-> s5
    click s1 "../modules/projects.md"
    click s3 "../modules/projects.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `get_project_release_by_version` | `project_id: int`, `service: Annotated[ReleaseService, Depends(get_release_service)]`, `version: Annotated[str, Query(min_length=1, max_length=100)]` | `ReleaseRefusal` | - | `...` |
| `service.find_eligible_by_version` | - | - | - | - |
| `_release_refusal` | `exc: ReleaseRefusal` | - | - | `HTTPException(...)` |
| `HTTPException` | - | - | - | - |
| `exc.detail` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| get_project_release_by_version | service.find_eligible_by_version | 514 | `service.find_eligible_by_version(project_id, version)` |
| get_project_release_by_version | _release_refusal | 516 | `_release_refusal(exc)` |
| _release_refusal | HTTPException | 500 | `HTTPException(status_code=exc.status, detail=exc.detail(...))` |
| _release_refusal | exc.detail | 500 | `exc.detail(data not statically known)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `get_project_release_by_version` | `service.find_eligible_by_version` | 514 |
| external_call | `_release_refusal` | `HTTPException` | 500 |
| unresolved_call | `_release_refusal` | `exc.detail` | 500 |

## Behavior

This flow starts at `get_project_release_by_version` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
