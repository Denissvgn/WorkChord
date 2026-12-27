# SupplierCapacity

**Location:** `frontend/src/types/supplierQuota.ts:179`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierCapacity` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `status` | `'available' \| 'learning' \| 'unknown'` | Yes | — | — |
| `reason` | `string \| null` | No | — | — |
| `actor_id` | `number \| null` | No | — | — |
| `account_id` | `number \| null` | No | — | — |
| `quota_unit` | `'percent' \| 'cost' \| null` | No | — | — |
| `currency` | `string \| null` | No | — | — |
| `catalog_key` | `string \| null` | No | — | — |
| `configured_model_alias` | `string \| null` | No | — | — |
| `effort` | `import('./agent').ModelEffort \| null` | No | — | — |
| `available_units` | `QuotaDecimal \| null` | No | — | — |
| `weight` | `SupplierCapacityWeight \| null` | No | — | — |
| `available_hours` | `QuotaDecimal \| null` | No | — | — |
| `target_utilization_percent` | `QuotaDecimal \| null` | No | — | — |
| `observation` | `QuotaObservation \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacity (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/team/QuotaModelWeights.tsx"]
    n2["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaModelWeights.md"
    click n2 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `account_id`, `actor_id`, `available_hours`, `available_units`, `catalog_key`, `configured_model_alias`, `currency`, `effort`, `observation`, `quota_unit`, `reason`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaModelWeights` | import | [QuotaModelWeights](../modules/QuotaModelWeights.md) | — |
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
