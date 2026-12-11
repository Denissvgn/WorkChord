# SupplierLedgerEntry

**Location:** `frontend/src/types/supplierQuota.ts:124`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierLedgerEntry` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `window_key` | `string \| null` | No | — | — |
| `kind` | `string` | Yes | — | — |
| `amount` | `QuotaDecimal` | Yes | — | — |
| `used_after` | `QuotaDecimal \| null` | No | — | — |
| `estimate` | `boolean` | Yes | — | — |
| `actor_id` | `number \| null` | No | — | — |
| `principal_id` | `number \| null` | No | — | — |
| `reason` | `string \| null` | No | — | — |
| `details` | `Record<string, unknown>` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actor_id`, `amount`, `created_at`, `details`, `estimate`, `id`, `kind`, `principal_id`, `reason`, `used_after`, `window_key` |
