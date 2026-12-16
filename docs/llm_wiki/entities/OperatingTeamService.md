# OperatingTeamService

**Location:** `backend/app/services/operating_teams.py:277`
**Kind:** Class
**Bases:** —
**Module:** [services_operating_teams](../modules/services_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamService` in `backend/app/services/operating_teams.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `save` | *(async)* `(data: OperatingTeamCreate \| OperatingTeamChange, team_id = None)` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamService (backend/app/services/operating_teams.py)"]
    n1["change_team (backend/app/routers/operating_teams.py)"]
    n2["create_team (backend/app/routers/operating_teams.py)"]
    n3["operator (backend/tests/test_operating_teams.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/services_operating_teams.md"
    click n1 "../modules/routers_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_operating_teams](../modules/services_operating_teams.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `change_team` | call | [routers_operating_teams](../modules/routers_operating_teams.md) | 1 |
| `create_team` | call | [routers_operating_teams](../modules/routers_operating_teams.md) | 1 |
| `operator` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
