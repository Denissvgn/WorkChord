# TeamCleanupPreview

**Location:** `backend/app/schemas/team.py:72`
**Kind:** Pydantic model
**Bases:** `TeamCleanupConfirmation`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `TeamCleanupPreview` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `profiles` | `int` | `profiles` | Yes | No | — | — | — | — |
| `agents` | `int` | `agents` | Yes | No | — | — | — | — |
| `people` | `int` | `people` | Yes | No | — | — | — | — |
| `assignments` | `int` | `assignments` | Yes | No | — | — | — | — |
| `runs` | `int` | `runs` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamCleanupPreview (backend/app/schemas/team.py)"]
    n1["TeamCleanupConfirmation (backend/app/schemas/team.py)"]
    n2["clean_team_directory (backend/app/routers/team.py)"]
    n3["preview_team_cleanup (backend/app/routers/team.py)"]
    n4["observe_team_cleanup (backend/app/services/team_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/team_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `agents`, `assignments`, `people`, `profiles`, `runs` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TeamCleanupConfirmation` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `clean_team_directory` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `preview_team_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `observe_team_cleanup` | call | [team_cleanup](../modules/team_cleanup.md) | 1 |
