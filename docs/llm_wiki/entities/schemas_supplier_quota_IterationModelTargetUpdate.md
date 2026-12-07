# IterationModelTargetUpdate

**Location:** `backend/app/schemas/supplier_quota.py:507`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Set the iteration's target for one model (its share of the account's projected quota); null clears it.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `target_utilization_percent` | `Optional[Annotated[Decimal, Field(gt=0, le=100, max_digits=9, decimal_places=6, allow_inf_nan=False)]]` | `target_utilization_percent` | Yes | Yes | — | — | — | — |
| `account_id` | `Optional[int]` | `account_id` | No | Yes | `None` | ge=1 | — | — |
| `expected_revision` | `Optional[int]` | `expected_revision` | No | Yes | `None` | ge=1 | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTargetUpdate (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["set_iteration_model_target (backend/app/routers/iterations.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/iterations.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `expected_revision`, `target_utilization_percent` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `set_iteration_model_target` | type_reference | [iterations](../modules/iterations.md) | — |
