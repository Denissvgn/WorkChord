# SupplierCostLimits

**Location:** `backend/app/schemas/supplier_quota.py:244`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_supplier_quota](../modules/schemas_supplier_quota.md)

## Description

_Auto-generated from `SupplierCostLimits` in `backend/app/schemas/supplier_quota.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `currency` | `Optional[str]` | `currency` | Yes | Yes | — | — | — | — |
| `resets_at` | `datetime` | `resets_at` | Yes | No | — | — | — | — |
| `total` | `Optional[Decimal]` | `total` | Yes | Yes | — | — | — | — |
| `spent` | `Optional[Decimal]` | `spent` | Yes | Yes | — | — | — | — |
| `reserved` | `Optional[Decimal]` | `reserved` | Yes | Yes | — | — | — | — |
| `remaining` | `Optional[Decimal]` | `remaining` | Yes | Yes | — | — | — | — |
| `min_reservation` | `Optional[Decimal]` | `min_reservation` | Yes | Yes | — | — | — | — |
| `allocated` | `Optional[Decimal]` | `allocated` | Yes | Yes | — | — | — | — |
| `unallocated` | `Optional[Decimal]` | `unallocated` | Yes | Yes | — | — | — | — |
| `spent_percent` | `Optional[Decimal]` | `spent_percent` | Yes | Yes | — | — | — | — |
| `reserved_percent` | `Optional[Decimal]` | `reserved_percent` | Yes | Yes | — | — | — | — |
| `allocated_percent` | `Optional[Decimal]` | `allocated_percent` | Yes | Yes | — | — | — | — |
| `limit_reached` | `bool` | `limit_reached` | Yes | No | — | — | — | — |
| `allocations` | `list[SupplierAllocationResponse]` | `allocations` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCostLimits (backend/app/schemas/supplier_quota.py)"]
    n1["BaseModel"]
    n2["list_supplier_allocations (backend/app/routers/supplier_accounts.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_supplier_quota.md"
    click n2 "../modules/supplier_accounts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_supplier_quota](../modules/schemas_supplier_quota.md) | 0 | `allocated`, `allocated_percent`, `allocations`, `currency`, `limit_reached`, `min_reservation`, `remaining`, `reserved`, `reserved_percent`, `resets_at`, `spent`, `spent_percent` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `list_supplier_allocations` | type_reference | [supplier_accounts](../modules/supplier_accounts.md) | — |
