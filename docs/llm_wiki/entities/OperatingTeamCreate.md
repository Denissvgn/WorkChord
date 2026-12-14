# OperatingTeamCreate

**Location:** `backend/app/schemas/operating_teams.py:33`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `OperatingTeamCreate` in `backend/app/schemas/operating_teams.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `name` | `Name` | `name` | Yes | No | — | — | — | — |
| `members` | `list[ActorRef]` | `members` | No | No | factory: `list` | max_length=500 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["OperatingTeamCreate (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["create_team (backend/app/routers/operating_teams.py)"]
    n3["OperatingTeamService.save (backend/app/services/operating_teams.py)"]
    n4["test_backfill_is_reviewed_restartable_and_never_guesses (backend/tests/test_operating_teams.py)"]
    n5["test_directory_visibility_and_reuse (backend/tests/test_operating_teams.py)"]
    n6["test_scope_and_imports (backend/tests/test_operating_teams.py)"]
    n7["test_shared_profile_never_grants_sibling_membership (backend/tests/test_operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/services_operating_teams.md"
    click n4 "../modules/test_operating_teams.md"
    click n5 "../modules/test_operating_teams.md"
    click n6 "../modules/test_operating_teams.md"
    click n7 "../modules/test_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `members`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `create_team` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `OperatingTeamService.save` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
| `test_backfill_is_reviewed_restartable_and_never_guesses` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
| `test_directory_visibility_and_reuse` | call | [test_operating_teams](../modules/test_operating_teams.md) | 4 |
| `test_scope_and_imports` | call | [test_operating_teams](../modules/test_operating_teams.md) | 2 |
| `test_shared_profile_never_grants_sibling_membership` | call | [test_operating_teams](../modules/test_operating_teams.md) | 1 |
