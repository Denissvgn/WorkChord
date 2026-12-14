# OperatingTeamChange

**Location:** `backend/app/schemas/operating_teams.py:40`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamChange` in `backend/app/schemas/operating_teams.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_version` | `int` | `expected_version` | Yes | No | — | gt=0; strict=True | — | — |
| `name` | `Name \| None` | `name` | No | Yes | `None` | — | — | — |
| `members` | `list[ActorRef] \| None` | `members` | No | Yes | `None` | max_length=500 | — | — |
| `archived` | `bool \| None` | `archived` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamChange (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["change_team (backend/app/routers/operating_teams.py)"]
    n3["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n4["test_directory_visibility_and_reuse (backend/tests/test_operating_teams.py)"]
    n5["test_scope_and_imports (backend/tests/test_operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/services_operating_teams.md"
    click n4 "../modules/test_operating_teams.md"
    click n5 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `archived`, `expected_version`, `members`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `change_team` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `OperatingTeamService.save` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `test_directory_visibility_and_reuse` | call | [test_operating_teams](../modules/test_operating_teams.md) | 3 |
| `test_scope_and_imports` | call | [test_operating_teams](../modules/test_operating_teams.md) | 2 |
