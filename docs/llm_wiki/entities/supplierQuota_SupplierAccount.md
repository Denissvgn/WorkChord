# SupplierAccount

**Location:** `frontend/src/types/supplierQuota.ts:80`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierAccount` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `key` | `string` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `provider` | `string` | Yes | — | — |
| `harness` | `string \| null` | No | — | — |
| `kind` | `SupplierAccountKind` | Yes | — | — |
| `quota_unit` | `'percent' \| 'cost'` | Yes | — | — |
| `currency` | `string \| null` | No | — | — |
| `billing_cycle_day` | `number \| null` | No | — | — |
| `default_target_utilization_percent` | `QuotaDecimal` | Yes | — | — |
| `state` | `'active' \| 'disabled'` | Yes | — | — |
| `created_by` | `'auto' \| 'person'` | Yes | — | — |
| `revision` | `number` | Yes | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |
| `amounts_visible` | `boolean` | Yes | — | — |
| `flagged_runs` | `Record<string, number> \| null` | No | — | — |
| `windows` | `SupplierWindow[]` | Yes | — | — |
| `actors` | `SupplierActorSummary[]` | Yes | — | — |
| `min_reservation` | `QuotaDecimal \| null` | No | — | — |
| `cost_limits` | `SupplierCostLimits \| null` | No | — | — |
| `dispatch_holds` | `SupplierDispatchHold[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierAccount (frontend/src/types/supplierQuota.ts)"]
    n1["QuotaAccountPanel (frontend/src/components/team/QuotaAccountPanel.tsx)"]
    n2["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n3["monthWindow (frontend/src/components/team/quotaAdminModel.ts)"]
    n4["QuotaCostLimits (frontend/src/components/team/QuotaCostLimits.tsx)"]
    n5["QuotaLedger (frontend/src/components/team/QuotaLedger.tsx)"]
    n6["QuotaModelWeights (frontend/src/components/team/QuotaModelWeights.tsx)"]
    n7["frontend/src/services/supplierQuotaService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaAccountPanel.md"
    click n2 "../modules/QuotaAdministration.test.md"
    click n3 "../modules/quotaAdminModel.md"
    click n4 "../modules/QuotaCostLimits.md"
    click n5 "../modules/QuotaLedger.md"
    click n6 "../modules/QuotaModelWeights.md"
    click n7 "../modules/supplierQuotaService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actors`, `amounts_visible`, `billing_cycle_day`, `cost_limits`, `created_at`, `created_by`, `currency`, `default_target_utilization_percent`, `dispatch_holds`, `flagged_runs`, `harness`, `id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaAccountPanel` | type_reference | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) | — |
| `QuotaAdministration.test` | import | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) | — |
| `monthWindow` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `QuotaCostLimits` | type_reference | [QuotaCostLimits](../modules/QuotaCostLimits.md) | — |
| `QuotaLedger` | type_reference | [QuotaLedger](../modules/QuotaLedger.md) | — |
| `QuotaModelWeights` | type_reference | [QuotaModelWeights](../modules/QuotaModelWeights.md) | — |
| `supplierQuotaService` | import | [supplierQuotaService](../modules/supplierQuotaService.md) | — |
