# SupplierWindowState

**Location:** `frontend/src/types/supplierQuota.ts:22`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierWindowState` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `starts_at` | `string` | Yes | — | — |
| `resets_at` | `string` | Yes | — | — |
| `used` | `QuotaDecimal \| null` | No | — | — |
| `estimated` | `QuotaDecimal \| null` | No | — | — |
| `reserved` | `QuotaDecimal \| null` | No | — | — |
| `remaining` | `QuotaDecimal \| null` | No | — | — |
| `used_percent` | `QuotaDecimal` | Yes | — | — |
| `remaining_percent` | `QuotaDecimal` | Yes | — | — |
| `source` | `SupplierWindowSource` | Yes | — | — |
| `observed_at` | `string \| null` | No | — | — |
| `age_seconds` | `number \| null` | No | — | — |
| `stale` | `boolean` | Yes | — | — |
| `reset_pending` | `boolean` | Yes | — | — |
| `revision` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `age_seconds`, `estimated`, `observed_at`, `remaining`, `remaining_percent`, `reserved`, `reset_pending`, `resets_at`, `revision`, `source`, `stale`, `starts_at` |
