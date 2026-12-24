# change_team

**Entry point:** `change_team` (`http`)
**Source:** [routers_operating_teams](../modules/routers_operating_teams.md)
**Modules touched:** [routers_operating_teams](../modules/routers_operating_teams.md), [services_operating_teams](../modules/services_operating_teams.md)

## Call sequence

> Static overview in presentation order, not runtime execution order. Arrows retain captured callers; representative internal continuations and boundary examples precede repeated helper detail.

<!-- Auto-generated from static call edges. Dashed arrows are external or unresolved calls. Reviewed runtime conditions and side effects belong in Behavior. -->
```mermaid
sequenceDiagram
    participant p0 as change_team
    participant p1 as OperatingTeamService(…).save
    participant p2 as OperatingTeamService
    participant p3 as HTTPException
    participant p4 as str
    p0-->>p1: OperatingTeamService(…).save(data, team_id)
    p0->>p2: OperatingTeamService
    p0-->>p3: HTTPException(404, str(...))
    p0-->>p4: str(exc)
    p0-->>p3: HTTPException(400, str(...))
    p0-->>p4: str(exc)
```

> Call sequence diagram shows 6 of 6 interactions; 0 omitted to keep the visualization within the 30-interaction and generated-diagram limits, with uncertain identities omitted rather than inferred.

> Captured boundary calls: external 4 of 4 (0 omitted); unresolved 1 of 1 (0 omitted). These counts cover the captured static trace.
> Detailed flow queries retain their own coverage and limits; omitted paths may execute at runtime.

## Data flow

<!-- Auto-generated static analysis. Treat values and boundaries as best-effort hints, not runtime proof. -->

### Analysis coverage

**Effect analysis evaluated.** Flow assembly and source effect analysis are separate; empty observations do not prove an empty handler body.

Source steps: 2; effect analysis evaluated: 2, partial: 0, unavailable: 0. Counts include steps omitted from the displayed trace.

Collector observations for 2 source steps with known totals: observed: 7, emitted: 7, omitted: 0. Unavailable totals are excluded.

```mermaid
flowchart LR
    s1["1. change_team"]
    s2["2. OperatingTeamService(…).save"]
    s3["3. OperatingTeamService"]
    s4["4. HTTPException"]
    s5["5. str"]
    s6["6. HTTPException"]
    s7["7. str"]
    s1 -. "OperatingTeamService(…).save(data, team_id)" .-> s2
    s1 -->|"OperatingTeamService(db)"| s3
    s1 -. "HTTPException(404, str(...))" .-> s4
    s1 -. "str(exc)" .-> s5
    s1 -. "HTTPException(400, str(...))" .-> s6
    s1 -. "str(exc)" .-> s7
    click s1 "../modules/routers_operating_teams.md"
    click s3 "../modules/services_operating_teams.md"
```

### Step data

| Step | Inputs | Reads | Writes | Returns |
|---|---|---|---|---|
| `change_team` | `db: Session`, `team_id: int`, `data: OperatingTeamChange` | `NotFoundError` | - | `...` |
| `OperatingTeamService(…).save` | - | - | - | - |
| `OperatingTeamService` | `db` | - | `self.db` | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |
| `HTTPException` | - | - | - | - |
| `str` | - | - | - | - |

### Call data

| From | To | Line | Call |
|---|---|---:|---|
| change_team | OperatingTeamService(…).save | 60 | `OperatingTeamService(db).save(data, team_id)` |
| change_team | OperatingTeamService | 60 | `OperatingTeamService(db)` |
| change_team | HTTPException | 62 | `HTTPException(404, str(...))` |
| change_team | str | 62 | `str(exc)` |
| change_team | HTTPException | 64 | `HTTPException(400, str(...))` |
| change_team | str | 64 | `str(exc)` |

### Boundary effects

*No boundary-effect observations were captured in this static trace.*

### Static analysis gaps

| Kind | Step | Target | Line |
|---|---|---|---:|
| unresolved_call | `change_team` | `OperatingTeamService(db).save` | 60 |
| external_call | `change_team` | `HTTPException` | 62 |
| external_call | `change_team` | `HTTPException` | 64 |

## Behavior

This flow starts at `change_team` and is classified as `http`. The generated call and data-flow sections are bounded static projections; runtime conditions and side effects require source-level confirmation.
