# SupplierTrainingReceipt

**Location:** `backend/app/schemas/supplier_quota.py:429`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierTrainingReceipt` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `run_id` | `int` | `run_id` | Yes | No | — | — | — | — |
| `eligible` | `bool` | `eligible` | Yes | No | — | — | — | — |
| `reason` | `str \| None` | `reason` | Yes | Yes | — | — | — | — |
| `active_hours` | `Decimal` | `active_hours` | Yes | No | — | — | — | — |
| `delta` | `Decimal` | `delta` | Yes | No | — | — | — | — |
| `resolution_percent` | `Decimal` | `resolution_percent` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierTrainingReceipt (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["record_supplier_run_attribution (backend/app/routers/supplier_accounts.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `active_hours`, `delta`, `eligible`, `reason`, `resolution_percent`, `run_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_supplier_run_attribution` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
