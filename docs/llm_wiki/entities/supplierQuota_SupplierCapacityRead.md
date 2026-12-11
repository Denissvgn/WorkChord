# SupplierCapacityRead

**Location:** `frontend/src/types/supplierQuota.ts:168`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierCapacityRead` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `computed_at` | `string` | Yes | — | — |
| `models` | `SupplierCapacity[]` | Yes | — | — |
| `agents` | `SupplierCapacity[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacityRead (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n2["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaAdministration.test.md"
    click n2 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `agents`, `computed_at`, `models` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaAdministration.test` | import | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) | — |
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
