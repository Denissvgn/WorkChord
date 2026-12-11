# IterationModelTarget

**Location:** `backend/app/schemas/supplier_quota.py:595`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `IterationModelTarget` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration_id` | `int` | `iteration_id` | Yes | No | — | — | — | — |
| `account_id` | `int` | `account_id` | Yes | No | — | — | — | — |
| `account_key` | `str` | `account_key` | Yes | No | — | — | — | — |
| `catalog_entry_id` | `int` | `catalog_entry_id` | Yes | No | — | — | — | — |
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | — | — | — |
| `target_utilization_percent` | `Optional[Decimal]` | `target_utilization_percent` | No | Yes | `None` | — | — | — |
| `revision` | `Optional[int]` | `revision` | No | Yes | `None` | — | — | — |
| `updated_at` | `Optional[datetime]` | `updated_at` | No | Yes | `None` | — | — | — |
| `in_use` | `bool` | `in_use` | Yes | No | — | — | — | — |
| `utilization` | `Optional[QuotaUtilization]` | `utilization` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTarget (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `account_id`, `account_key`, `catalog_entry_id`, `catalog_key`, `in_use`, `iteration_id`, `revision`, `target_utilization_percent`, `updated_at`, `utilization` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
