# SupplierAllocationResponse

**Location:** `backend/app/schemas/supplier_quota.py:228`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierAllocationResponse` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `actor_id` | `int` | `actor_id` | Yes | No | — | — | — | — |
| `actor_name` | `str` | `actor_name` | Yes | No | — | — | — | — |
| `revision` | `int` | `revision` | Yes | No | — | — | — | — |
| `amount` | `Optional[Decimal]` | `amount` | Yes | Yes | — | — | — | — |
| `spent` | `Optional[Decimal]` | `spent` | Yes | Yes | — | — | — | — |
| `reserved` | `Optional[Decimal]` | `reserved` | Yes | Yes | — | — | — | — |
| `remaining` | `Optional[Decimal]` | `remaining` | Yes | Yes | — | — | — | — |
| `share_of_total_percent` | `Optional[Decimal]` | `share_of_total_percent` | Yes | Yes | — | — | — | — |
| `spent_percent` | `Decimal` | `spent_percent` | Yes | No | — | — | — | — |
| `limit_reached` | `bool` | `limit_reached` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAllocationResponse (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n0 --> n1
    click n0 "../modules/schemas_supplier_quota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `actor_id`, `actor_name`, `amount`, `limit_reached`, `remaining`, `reserved`, `revision`, `share_of_total_percent`, `spent`, `spent_percent`, `updated_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
