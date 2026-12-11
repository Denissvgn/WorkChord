# BindingCleanupAgent

**Location:** `backend/app/schemas/team.py:46`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `BindingCleanupAgent` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `bindings` | `int` | `bindings` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BindingCleanupAgent (backend/app/schemas/team.py)"]
    n1["BaseModel"]
    n2["binding_cleanup (backend/app/services/model_binding_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_team.md"
    click n2 "../modules/model_binding_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `bindings`, `id`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `binding_cleanup` | call | [model_binding_cleanup](../modules/model_binding_cleanup.md) | 1 |
