# DirectoryActor

**Location:** `backend/app/schemas/operating_teams.py:16`
**Kind:** Pydantic model
**Bases:** `ActorRef`
**Module:** [schemas_operating_teams](../modules/schemas_operating_teams.md)

## Description

_Auto-generated from `DirectoryActor` in `backend/app/schemas/operating_teams.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `profile_id` | `int \| None` | `profile_id` | Yes | Yes | — | — | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `role` | `str` | `role` | Yes | No | — | — | — | — |
| `capabilities` | `list[str]` | `capabilities` | Yes | No | — | — | — | — |
| `available` | `bool` | `available` | Yes | No | — | — | — | — |
| `reason` | `str \| None` | `reason` | Yes | Yes | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DirectoryActor (backend/app/schemas/operating_teams.py)"]
    n1["ActorRef (backend/app/schemas/operating_teams.py)"]
    n2["_actors (backend/app/services/operating_teams.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_operating_teams.md"
    click n1 "../modules/schemas_operating_teams.md"
    click n2 "../modules/services_operating_teams.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_operating_teams](../modules/schemas_operating_teams.md) | 0 | `available`, `capabilities`, `display_name`, `profile_id`, `reason`, `role` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ActorRef` | [schemas_operating_teams](../modules/schemas_operating_teams.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_actors` | call | [services_operating_teams](../modules/services_operating_teams.md) | 1 |
