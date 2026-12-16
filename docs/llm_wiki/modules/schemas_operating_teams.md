# operating_teams Module

**Path:** `backend/app/schemas/operating_teams.py`

## Description

Typed references, never provisioning payloads.

## Imports

| Source | Symbols |
|--------|---------|
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `StringConstraints` |
| `typing` | `Annotated`, `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/routers/operating_teams.py"]
    n1["backend/app/schemas/operating_teams.py"]
    n2["backend/app/services/operating_teams.py"]
    n3["backend/app/services/team_transition.py"]
    n4["backend/tests/test_operating_teams.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n2 --> n1
    n3 --> n1
    n3 --> n2
    n4 --> n1
    n4 --> n2
    n4 --> n3
    click n0 "../modules/routers_operating_teams.md"
    click n1 "../modules/schemas_operating_teams.md"
    click n2 "../modules/services_operating_teams.md"
    click n3 "../modules/team_transition.md"
    click n4 "../modules/test_operating_teams.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_operating_teams](../modules/routers_operating_teams.md) |
| Inbound | [services_operating_teams](../modules/services_operating_teams.md) |
| Inbound | [team_transition](../modules/team_transition.md) |
| Inbound | [test_operating_teams](../modules/test_operating_teams.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Name](../entities/Name.md) | Type alias | 6 | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]` | — |
| [ActorRef](../entities/schemas_operating_teams_ActorRef.md) | Pydantic model | 9 | `BaseModel` | — |
| [DirectoryActor](../entities/schemas_operating_teams_DirectoryActor.md) | Pydantic model | 16 | `ActorRef` | — |
| [ActorDirectory](../entities/schemas_operating_teams_ActorDirectory.md) | Pydantic model | 25 | `BaseModel` | — |
| [OperatingTeamCreate](../entities/OperatingTeamCreate.md) | Pydantic model | 33 | `BaseModel` | — |
| [OperatingTeamChange](../entities/OperatingTeamChange.md) | Pydantic model | 40 | `BaseModel` | — |
| [OperatingTeamResponse](../entities/OperatingTeamResponse.md) | Pydantic model | 49 | `BaseModel` | — |
| [TeamReviewRecord](../entities/schemas_operating_teams_TeamReviewRecord.md) | Pydantic model | 58 | `BaseModel` | Display context for one entry in an operator's transition report. |
| [TeamTransitionReport](../entities/TeamTransitionReport.md) | Pydantic model | 71 | `BaseModel` | — |
| [PositiveId](../entities/PositiveId.md) | Type alias | 82 | `Annotated[int, Field(gt=0)]` | — |
| [TeamMapping](../entities/TeamMapping.md) | Pydantic model | 85 | `BaseModel` | Only fill missing references. No actor, grant, account or credential payloads. |
| [TeamMappingResult](../entities/TeamMappingResult.md) | Pydantic model | 96 | `BaseModel` | — |
