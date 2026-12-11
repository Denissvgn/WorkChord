# SupplierLedgerPage

**Location:** `frontend/src/types/supplierQuota.ts:138`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierLedgerPage` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `items` | `SupplierLedgerEntry[]` | Yes | — | — |
| `has_more` | `boolean` | Yes | — | — |
| `next_before_id` | `number \| null` | No | — | — |
| `limit` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierLedgerPage (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `has_more`, `items`, `limit`, `next_before_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
