# SupplierActorSummary

**Location:** `backend/app/schemas/supplier_quota.py:193`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierActorSummary` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `display_name` | `str` | `display_name` | Yes | No | — | — | — | — |
| `enabled` | `bool` | `enabled` | Yes | No | — | — | — | — |
| `session_limited_until` | `Optional[datetime]` | `session_limited_until` | Yes | Yes | — | — | — | — |
| `assignment_source` | `Literal['admin', 'automatic', 'unknown']` | `assignment_source` | No | No | `'unknown'` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierActorSummary (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `assignment_source`, `display_name`, `enabled`, `id`, `name`, `session_limited_until` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
