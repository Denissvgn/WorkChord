# ModelCleanupDuplicate

**Location:** `backend/app/schemas/team.py:33`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `ModelCleanupDuplicate` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `remove` | `str` | `remove` | Yes | No | — | — | — | — |
| `keep` | `str` | `keep` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCleanupDuplicate (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["model_cleanup (backend/app/services/model_catalog_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/model_catalog_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `keep`, `remove` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `model_cleanup` | call | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | 1 |
