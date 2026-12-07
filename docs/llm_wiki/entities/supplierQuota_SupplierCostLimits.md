# SupplierCostLimits

**Location:** `frontend/src/types/supplierQuota.ts:53`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierCostLimits` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `currency` | `string \| null` | No | — | — |
| `resets_at` | `string` | Yes | — | — |
| `total` | `QuotaDecimal \| null` | No | — | — |
| `spent` | `QuotaDecimal \| null` | No | — | — |
| `reserved` | `QuotaDecimal \| null` | No | — | — |
| `remaining` | `QuotaDecimal \| null` | No | — | — |
| `min_reservation` | `QuotaDecimal \| null` | No | — | — |
| `allocated` | `QuotaDecimal \| null` | No | — | — |
| `unallocated` | `QuotaDecimal \| null` | No | — | — |
| `spent_percent` | `QuotaDecimal` | Yes | — | — |
| `reserved_percent` | `QuotaDecimal` | Yes | — | — |
| `allocated_percent` | `QuotaDecimal` | Yes | — | — |
| `limit_reached` | `boolean` | Yes | — | — |
| `allocations` | `SupplierAllocation[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `allocated`, `allocated_percent`, `allocations`, `currency`, `limit_reached`, `min_reservation`, `remaining`, `reserved`, `reserved_percent`, `resets_at`, `spent`, `spent_percent` |
