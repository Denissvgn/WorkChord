# SupplierWeightSampleResponse

**Location:** `backend/app/schemas/supplier_quota.py:339`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierWeightSampleResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `window_key` | `str` | `window_key` | Yes | No | — | — | — | — |
| `used_before` | `Decimal` | `used_before` | Yes | No | — | — | — | — |
| `used_after` | `Decimal` | `used_after` | Yes | No | — | — | — | — |
| `run_hours` | `Decimal` | `run_hours` | Yes | No | — | — | — | — |
| `sample` | `Decimal` | `sample` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWeightSampleResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `run_hours`, `sample`, `used_after`, `used_before`, `window_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
