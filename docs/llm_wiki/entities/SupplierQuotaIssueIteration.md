# SupplierQuotaIssueIteration

**Location:** `backend/app/schemas/supplier_quota.py:519`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

An open iteration sharing the over-committed window instance (named only when the reader may read it).

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `iteration_id` | `int` | `iteration_id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `start_date` | `str` | `start_date` | Yes | No | — | — | — | — |
| `end_date` | `str` | `end_date` | Yes | No | — | — | — | — |
| `is_current` | `bool` | `is_current` | Yes | No | — | — | — | — |
| `planned_units` | `Optional[float]` | `planned_units` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaIssueIteration (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `end_date`, `is_current`, `iteration_id`, `name`, `planned_units`, `start_date` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
