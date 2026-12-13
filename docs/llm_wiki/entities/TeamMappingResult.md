# TeamMappingResult

**Location:** `backend/app/schemas/operating_teams.py:96`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `TeamMappingResult` in `backend/app/schemas/operating_teams.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `dry_run` | `bool` | `dry_run` | Yes | No | — | — | — | — |
| `digest` | `str` | `digest` | Yes | No | — | — | — | — |
| `changed` | `list[str]` | `changed` | Yes | No | — | — | — | — |
| `remaining` | `TeamTransitionReport` | `remaining` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMappingResult (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["map_existing (backend/app/routers/operating_teams.py)"]
    n3["TeamTransition.map_existing (backend/app/services/team_transition.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/team_transition.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `changed`, `digest`, `dry_run`, `remaining` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `map_existing` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `TeamTransition.map_existing` | call | [team_transition](../modules/team_transition.md) | 1 |
