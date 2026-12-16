# ActorDirectory

**Location:** `backend/app/schemas/operating_teams.py:25`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `ActorDirectory` in `backend/app/schemas/operating_teams.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `required` | `bool` | `required` | Yes | No | — | — | — | — |
| `items` | `list[DirectoryActor]` | `items` | Yes | No | — | — | — | — |
| `next_offset` | `int \| None` | `next_offset` | Yes | Yes | — | — | — | — |
| `roster_complete` | `bool` | `roster_complete` | Yes | No | — | — | — | — |
| `roster_reason` | `str \| None` | `roster_reason` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ActorDirectory (backend/app/schemas/operating_teams.py)"]
    n1["BaseModel"]
    n2["directory (backend/app/routers/operating_teams.py)"]
    n3["actor_directory (backend/app/services/operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n2 "../modules/routers_operating_teams.md"
    click n3 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `items`, `next_offset`, `required`, `roster_complete`, `roster_reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `directory` | type_reference | [routers_operating_teams](../modules/routers_operating_teams.md) | — |
| `actor_directory` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
| `actor_directory` | type_reference | [services_operating_teams](../modules/services_operating_teams.md) | — |
