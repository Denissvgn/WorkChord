# IterationModelTargetList

**Location:** `backend/app/schemas/supplier_quota.py:537`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `IterationModelTargetList` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration_id` | `int` | `iteration_id` | Yes | No | — | — | — | — |
| `iteration_revision` | `int` | `iteration_revision` | Yes | No | — | — | — | — |
| `targets` | `list[IterationModelTarget]` | `targets` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTargetList (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["get_iteration_model_target (backend/app/routers/iterations.py)"]
    n3["list_iteration_model_targets (backend/app/routers/iterations.py)"]
    n4["set_iteration_model_target (backend/app/routers/iterations.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/iterations.md"
    click n3 "../modules/iterations.md"
    click n4 "../modules/iterations.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `iteration_id`, `iteration_revision`, `targets` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_iteration_model_target` | type_reference | [iterations](../modules/iterations.md) | — |
| `list_iteration_model_targets` | type_reference | [iterations](../modules/iterations.md) | — |
| `set_iteration_model_target` | type_reference | [iterations](../modules/iterations.md) | — |
