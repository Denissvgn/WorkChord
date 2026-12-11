# SupplierAccountCreate

**Location:** `frontend/src/types/supplierQuota.ts:106`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierAccountCreate` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `name` | `string` | Yes | — | — |
| `provider` | `string` | Yes | — | — |
| `kind` | `SupplierAccountKind` | Yes | — | — |
| `harness` | `string` | No | — | — |
| `currency` | `string` | No | — | — |
| `month_limit` | `number` | No | — | — |
| `billing_cycle_day` | `number` | No | — | — |
| `reason` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccountCreate (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `billing_cycle_day`, `currency`, `harness`, `kind`, `month_limit`, `name`, `provider`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
