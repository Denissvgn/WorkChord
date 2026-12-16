# create_team

**Entry point:** `create_team` (`http`)
**Source:** [routers_operating_teams](../modules/routers_operating_teams.md)
**Modules touched:** [routers_operating_teams](../modules/routers_operating_teams.md), [services_operating_teams](../modules/services_operating_teams.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as create_team
    participant p1 as OperatingTeamService(…).save
    participant p2 as OperatingTeamService
    participant p3 as HTTPException
    participant p4 as str
    p0-->>p1: OperatingTeamService(…).save(data)
    p0->>p2: OperatingTeamService
    p0-->>p3: HTTPException(400, str(...))
    p0-->>p4: str(exc)
```

> Call sequence diagram shows 4 of 4 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 2 of 2 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis partially available.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 1, partial: 0, unavailable: 1. Counts include steps omitted from the displayed trace.

Collector observations for 1 source steps with known totals: observed: 3, emitted: 3, omitted: 0. Unavailable totals are excluded.

- Callable record unavailable for one or more source steps; those steps have no represented callable body.
- Effect collector totals unavailable; observed counts cover captured records only.

| Step | Callable record | Effect analysis | Collector totals | Observed | Emitted | Omitted |
|---|---|---|---|---:|---:|---:|
| `create_team` | `available` | `evaluated` | `available` | `3` | `3` | `0` |
| `OperatingTeamService(…).save` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `OperatingTeamService` | `unavailable` | `unavailable` | `unavailable` | — | — | — |
| `HTTPException` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |
| `str` | `not_applicable` | `not_applicable` | `not_applicable` | — | — | — |

```mermaid
flowchart LR
    s1["1. create_team"]
    s2["2. OperatingTeamService(…).save"]
    s3["3. OperatingTeamService"]
    s4["4. HTTPException"]
    s5["5. str"]
    s1 -. "OperatingTeamService(…).save(data)" .-> s2
    s1 -->|"OperatingTeamService(db)"| s3
    s1 -. "HTTPException(400, str(...))" .-> s4
    s1 -. "str(exc)" .-> s5
    click s1 "../modules/routers_operating_teams.md"
    click s3 "../modules/services_operating_teams.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `create_team` | `db: Session`, `data: OperatingTeamCreate` | - | - | `...` |
| `OperatingTeamService(…).save` | - | - | - | - |
| `OperatingTeamService` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| create_team | OperatingTeamService(…).save | 49 | `OperatingTeamService(db).save(data)` |
| create_team | OperatingTeamService | 49 | `OperatingTeamService(db)` |
| create_team | HTTPException | 51 | `HTTPException(400, str(...))` |
| create_team | str | 51 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `create_team` | `OperatingTeamService(db).save` | 49 |
| external_call | `create_team` | `HTTPException` | 51 |

## Behavior

This flow starts at `create_team` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
