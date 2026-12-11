# BindingCleanupPreview

**Location:** `backend/app/schemas/team.py:52`
**Kind:** Pydantic model
**Bases:** `TeamCleanupConfirmation`
**Module:** [schemas_team](../modules/schemas_team.md)

## Description

_Auto-generated from `BindingCleanupPreview` in `backend/app/schemas/team.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `agents` | `list[BindingCleanupAgent]` | `agents` | Yes | No | — | — | — | — |
| `bindings` | `int` | `bindings` | Yes | No | — | — | — | — |
| `hidden_by_catalog` | `int` | `hidden_by_catalog` | Yes | No | — | — | — | — |
| `live_work` | `bool` | `live_work` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BindingCleanupPreview (backend/app/schemas/team.py)"]
    n1["TeamCleanupConfirmation (backend/app/schemas/team.py)"]
    n2["apply_binding_cleanup (backend/app/routers/team.py)"]
    n3["preview_binding_cleanup (backend/app/routers/team.py)"]
    n4["binding_cleanup (backend/app/services/model_binding_cleanup.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_team.md"
    click n1 "../modules/schemas_team.md"
    click n2 "../modules/routers_team.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/model_binding_cleanup.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_team](../modules/schemas_team.md) | 0 | `agents`, `bindings`, `hidden_by_catalog`, `live_work` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `TeamCleanupConfirmation` | [schemas_team](../modules/schemas_team.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `apply_binding_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `preview_binding_cleanup` | type_reference | [routers_team](../modules/routers_team.md) | — |
| `binding_cleanup` | call | [model_binding_cleanup](../modules/model_binding_cleanup.md) | 1 |
| `binding_cleanup` | type_reference | [model_binding_cleanup](../modules/model_binding_cleanup.md) | — |
