# SupplierAccount

**Location:** `frontend/src/types/supplierQuota.ts:98`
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
    n1["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n2["AgentQuotaCoveragePanel (frontend/src/components/team/AgentQuotaCoveragePanel.tsx)"]
    n3["AgentQuotaSourceFields (frontend/src/components/team/AgentQuotaSourceFields.tsx)"]
    n4["frontend/src/components/team/ConnectSupplierAccount.tsx"]
    n5["QuotaAccountAgents (frontend/src/components/team/QuotaAccountAgents.tsx)"]
    n6["QuotaAccountPanel (frontend/src/components/team/QuotaAccountPanel.tsx)"]
    n7["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n8["monthWindow (frontend/src/components/team/quotaAdminModel.ts)"]
    n9["supplierAccountLabel (frontend/src/components/team/quotaAdminModel.ts)"]
    n10["supplierCapacityKey (frontend/src/components/team/quotaAdminModel.ts)"]
    n11["QuotaCostLimits (frontend/src/components/team/QuotaCostLimits.tsx)"]
    n12["hasApprovedQuota (frontend/src/components/team/quotaCoverageModel.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaReading.test.md"
    click n2 "../modules/AgentQuotaCoveragePanel.md"
    click n3 "../modules/AgentQuotaSourceFields.md"
    click n4 "../modules/ConnectSupplierAccount.md"
    click n5 "../modules/QuotaAccountAgents.md"
    click n6 "../modules/QuotaAccountPanel.md"
    click n7 "../modules/QuotaAdministration.test.md"
    click n8 "../modules/quotaAdminModel.md"
    click n9 "../modules/quotaAdminModel.md"
    click n10 "../modules/quotaAdminModel.md"
    click n11 "../modules/QuotaCostLimits.md"
    click n12 "../modules/quotaCoverageModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actors`, `amounts_visible`, `billing_cycle_day`, `cost_limits`, `created_at`, `created_by`, `currency`, `default_target_utilization_percent`, `dispatch_holds`, `flagged_runs`, `harness`, `id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaReading.test` | import | [QuotaReading.test](../modules/QuotaReading.test.md) | — |
| `AgentQuotaCoveragePanel` | type_reference | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) | — |
| `AgentQuotaSourceFields` | type_reference | [AgentQuotaSourceFields](../modules/AgentQuotaSourceFields.md) | — |
| `ConnectSupplierAccount` | import | [ConnectSupplierAccount](../modules/ConnectSupplierAccount.md) | — |
| `QuotaAccountAgents` | type_reference | [QuotaAccountAgents](../modules/QuotaAccountAgents.md) | — |
| `QuotaAccountPanel` | type_reference | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) | — |
| `QuotaAdministration.test` | import | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) | — |
| `monthWindow` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `supplierAccountLabel` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `supplierCapacityKey` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `QuotaCostLimits` | type_reference | [QuotaCostLimits](../modules/QuotaCostLimits.md) | — |
| `hasApprovedQuota` | type_reference | [quotaCoverageModel](../modules/quotaCoverageModel.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
