# SupplierQuotaTaskAtRisk

**Location:** `backend/app/schemas/supplier_quota.py:615`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

Work dated before the window resets that the window's remainder no longer covers.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `task_id` | `int` | `task_id` | Yes | No | — | — | — | — |
| `title` | `str` | `title` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | — | — | — |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | — | — | — |
| `start_date` | `str` | `start_date` | Yes | No | — | — | — | — |
| `planned_units` | `Optional[float]` | `planned_units` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaTaskAtRisk (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `catalog_key`, `configured_model_alias`, `effort`, `planned_units`, `start_date`, `task_id`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
