# ModelCleanupPreview

**Location:** `backend/app/schemas/team.py:38`
**Kind:** Pydantic model
**Bases:** `TeamCleanupConfirmation`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `ModelCleanupPreview` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `disabled` | `list[str]` | `disabled` | Yes | No | — | — | — | — |
| `duplicates` | `list[ModelCleanupDuplicate]` | `duplicates` | Yes | No | — | — | — | — |
| `bindings` | `int` | `bindings` | Yes | No | — | — | — | — |
| `remaining` | `int` | `remaining` | Yes | No | — | — | — | — |
| `blockers` | `list[str]` | `blockers` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCleanupPreview (backend/app/schemas/team.py)"]
    n1["TeamCleanupConfirmation (backend/app/schemas/team.py)"]
    n2["apply_model_cleanup (backend/app/routers/team.py)"]
    n3["preview_model_cleanup (backend/app/routers/team.py)"]
    n4["model_cleanup (backend/app/services/model_catalog_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/model_catalog_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `bindings`, `blockers`, `disabled`, `duplicates`, `remaining` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TeamCleanupConfirmation` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_model_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `preview_model_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `model_cleanup` | call | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | 1 |
| `model_cleanup` | type_reference | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | — |
