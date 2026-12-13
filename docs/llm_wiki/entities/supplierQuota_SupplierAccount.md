# SupplierAccount

**Location:** `frontend/src/types/supplierQuota.ts:81`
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
    n1["AgentQuotaCoveragePanel (frontend/src/components/team/AgentQuotaCoveragePanel.tsx)"]
    n2["AgentQuotaSourceFields (frontend/src/components/team/AgentQuotaSourceFields.tsx)"]
    n3["frontend/src/components/team/ConnectSupplierAccount.tsx"]
    n4["QuotaAccountAgents (frontend/src/components/team/QuotaAccountAgents.tsx)"]
    n5["QuotaAccountPanel (frontend/src/components/team/QuotaAccountPanel.tsx)"]
    n6["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n7["monthWindow (frontend/src/components/team/quotaAdminModel.ts)"]
    n8["supplierAccountLabel (frontend/src/components/team/quotaAdminModel.ts)"]
    n9["QuotaCostLimits (frontend/src/components/team/QuotaCostLimits.tsx)"]
    n10["hasApprovedQuota (frontend/src/components/team/quotaCoverageModel.ts)"]
    n11["QuotaLedger (frontend/src/components/team/QuotaLedger.tsx)"]
    n12["QuotaModelWeights (frontend/src/components/team/QuotaModelWeights.tsx)"]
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
    click n1 "../modules/AgentQuotaCoveragePanel.md"
    click n2 "../modules/AgentQuotaSourceFields.md"
    click n3 "../modules/ConnectSupplierAccount.md"
    click n4 "../modules/QuotaAccountAgents.md"
    click n5 "../modules/QuotaAccountPanel.md"
    click n6 "../modules/QuotaAdministration.test.md"
    click n7 "../modules/quotaAdminModel.md"
    click n8 "../modules/quotaAdminModel.md"
    click n9 "../modules/QuotaCostLimits.md"
    click n10 "../modules/quotaCoverageModel.md"
    click n11 "../modules/QuotaLedger.md"
    click n12 "../modules/QuotaModelWeights.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `actors`, `amounts_visible`, `billing_cycle_day`, `cost_limits`, `created_at`, `created_by`, `currency`, `default_target_utilization_percent`, `dispatch_holds`, `flagged_runs`, `harness`, `id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AgentQuotaCoveragePanel` | type_reference | [AgentQuotaCoveragePanel](../modules/AgentQuotaCoveragePanel.md) | — |
| `AgentQuotaSourceFields` | type_reference | [AgentQuotaSourceFields](../modules/AgentQuotaSourceFields.md) | — |
| `ConnectSupplierAccount` | import | [ConnectSupplierAccount](../modules/ConnectSupplierAccount.md) | — |
| `QuotaAccountAgents` | type_reference | [QuotaAccountAgents](../modules/QuotaAccountAgents.md) | — |
| `QuotaAccountPanel` | type_reference | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) | — |
| `QuotaAdministration.test` | import | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) | — |
| `monthWindow` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `supplierAccountLabel` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `QuotaCostLimits` | type_reference | [QuotaCostLimits](../modules/QuotaCostLimits.md) | — |
| `hasApprovedQuota` | type_reference | [quotaCoverageModel](../modules/quotaCoverageModel.md) | — |
| `QuotaLedger` | type_reference | [QuotaLedger](../modules/QuotaLedger.md) | — |
| `QuotaModelWeights` | type_reference | [QuotaModelWeights](../modules/QuotaModelWeights.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
