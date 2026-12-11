# SupplierObservationCreate

**Location:** `frontend/src/types/supplierQuota.ts:117`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierObservationCreate` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `window_key` | `string` | Yes | — | — |
| `used` | `number` | No | — | — |
| `remaining` | `number` | No | — | — |
| `reason` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierObservationCreate (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `reason`, `remaining`, `used`, `window_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
