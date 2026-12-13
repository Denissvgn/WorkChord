# InitiativeUpdate

**Location:** `backend/app/schemas/project.py:73`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_project](../modules/schemas_project.md)

## Description

Schema for updating an initiative.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `team_id` | `int \| None` | `team_id` | No | Yes | `None` | gt=0 | — | — |
| `expected_team_revision` | `str \| None` | `expected_team_revision` | No | Yes | `None` | — | — | — |
| `name` | `Optional[str]` | `name` | No | Yes | `None` | max_length=255; min_length=1 | — | — |
| `description` | `Optional[str]` | `description` | No | Yes | `None` | — | — | — |
| `owner_id` | `Optional[int]` | `owner_id` | No | Yes | `None` | — | — | — |
| `owner_profile_id` | `Optional[int]` | `owner_profile_id` | No | Yes | `None` | — | — | — |
| `health` | `Optional[ProjectHealth]` | `health` | No | Yes | `None` | — | — | — |
| `target_date` | `Optional[date]` | `target_date` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InitiativeUpdate (backend/app/schemas/project.py)"]
    n1["BaseModel"]
    n2["update_initiative (backend/app/routers/projects.py)"]
    n3["backend/app/schemas/__init__.py"]
    n4["ProjectService.update_initiative (backend/app/services/project_service.py)"]
    n5["TeamTransition.map_existing (backend/app/services/team_transition.py)"]
    n6["test_scope_and_imports (backend/tests/test_operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_project.md"
    click n2 "../modules/projects.md"
    click n3 "../modules/schemas___init__.md"
    click n4 "../modules/project_service.md"
    click n5 "../modules/team_transition.md"
    click n6 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_project](../modules/schemas_project.md) | 0 | `description`, `expected_team_revision`, `health`, `name`, `owner_id`, `owner_profile_id`, `target_date`, `team_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_initiative` | type_reference | [projects](../modules/projects.md) | — |
| `__init__` | import | [schemas___init__](../modules/schemas___init__.md) | — |
| `ProjectService.update_initiative` | type_reference | [project_service](../modules/project_service.md) | — |
| `TeamTransition.map_existing` | call | [team_transition](../modules/team_transition.md) | 1 |
| `test_scope_and_imports` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
