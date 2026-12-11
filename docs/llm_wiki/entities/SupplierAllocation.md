# SupplierAllocation

**Location:** `frontend/src/types/supplierQuota.ts:40`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierAllocation` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_id` | `number` | Yes | — | — |
| `actor_name` | `string` | Yes | — | — |
| `revision` | `number` | Yes | — | — |
| `amount` | `QuotaDecimal \| null` | No | — | — |
| `spent` | `QuotaDecimal \| null` | No | — | — |
| `reserved` | `QuotaDecimal \| null` | No | — | — |
| `remaining` | `QuotaDecimal \| null` | No | — | — |
| `share_of_total_percent` | `QuotaDecimal` | Yes | — | — |
| `spent_percent` | `QuotaDecimal` | Yes | — | — |
| `limit_reached` | `boolean` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actor_id`, `actor_name`, `amount`, `limit_reached`, `remaining`, `reserved`, `revision`, `share_of_total_percent`, `spent`, `spent_percent`, `updated_at` |
