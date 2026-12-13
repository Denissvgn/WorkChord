# OperatingTeamResponse

**Location:** `backend/app/schemas/operating_teams.py:49`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamResponse` in `backend/app/schemas/operating_teams.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `version` | `int` | `version` | Yes | No | — | — | — | — |
| `archived` | `bool` | `archived` | Yes | No | — | — | — | — |
| `members` | `list[ActorRef]` | `members` | Yes | No | — | — | — | — |
| `roster_complete` | `bool` | `roster_complete` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamResponse (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["change_team (backend/app/routers/operating_teams.py)"]
    n3["create_team (backend/app/routers/operating_teams.py)"]
    n4["teams (backend/app/routers/operating_teams.py)"]
    n5["list_teams (backend/app/services/operating_teams.py)"]
    n6["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/routers_operating_teams.md"
    click n4 "../modules/routers_operating_teams.md"
    click n5 "../modules/services_operating_teams.md"
    click n6 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `archived`, `id`, `members`, `name`, `roster_complete`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `change_team` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `create_team` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `teams` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `list_teams` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `list_teams` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `OperatingTeamService.save` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
