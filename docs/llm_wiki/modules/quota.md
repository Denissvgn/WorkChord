# quota Module

**Path:** `frontend/src/types/quota.ts`

## Description

/** Amounts arrive as decimal strings (exact on every database); numbers are accepted too. */

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `IterationModelTargetUpdate`, `QuotaDecimal`, `QuotaModelIdentity`, `QuotaUtilization`, `SupplierQuotaIssue`, `SupplierQuotaIssueCode`, `SupplierQuotaIssueParams`, `SupplierQuotaMessageKey`, `SupplierQuotaPercentBase` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/CapacitySection.tsx"]
    n1["frontend/src/components/capacity/CapacityTable.tsx"]
    n2["frontend/src/components/capacity/QuotaCapacity.test.tsx"]
    n3["frontend/src/components/capacity/quotaPlanning.ts"]
    n4["frontend/src/components/capacity/QuotaTargetEditor.tsx"]
    n5["frontend/src/components/capacity/QuotaUtilizationPanel.tsx"]
    n6["frontend/src/components/capacity/TeamList.tsx"]
    n7["frontend/src/components/team/quotaAdminModel.ts"]
    n8["frontend/src/services/iterationService.ts"]
    n9["frontend/src/types/iteration.ts"]
    n10["frontend/src/types/quota.ts"]
    n11["frontend/src/types/supplierQuota.ts"]
    n0 --> n3
    n0 --> n5
    n0 --> n6
    n0 --> n9
    n0 --> n10
    n1 --> n3
    n1 --> n4
    n1 --> n7
    n1 --> n10
    n2 --> n0
    n2 --> n3
    n2 --> n6
    n2 --> n9
    n2 --> n10
    n3 --> n10
    n4 --> n3
    n4 --> n7
    n4 --> n8
    n4 --> n10
    n5 --> n3
    n5 --> n7
    n5 --> n10
    n6 --> n1
    n6 --> n10
    n7 --> n10
    n7 --> n11
    n8 --> n9
    n8 --> n10
    n9 --> n10
    n11 --> n10
    click n0 "../modules/CapacitySection.md"
    click n1 "../modules/CapacityTable.md"
    click n2 "../modules/QuotaCapacity.test.md"
    click n3 "../modules/quotaPlanning.md"
    click n4 "../modules/QuotaTargetEditor.md"
    click n5 "../modules/QuotaUtilizationPanel.md"
    click n6 "../modules/TeamList.md"
    click n7 "../modules/quotaAdminModel.md"
    click n8 "../modules/iterationService.md"
    click n9 "../modules/types_iteration.md"
    click n10 "../modules/quota.md"
    click n11 "../modules/supplierQuota.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacitySection](../modules/CapacitySection.md) |
| Inbound | [CapacityTable](../modules/CapacityTable.md) |
| Inbound | [QuotaCapacity.test](../modules/QuotaCapacity.test.md) |
| Inbound | [quotaPlanning](../modules/quotaPlanning.md) |
| Inbound | [QuotaTargetEditor](../modules/QuotaTargetEditor.md) |
| Inbound | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) |
| Inbound | [TeamList](../modules/TeamList.md) |
| Inbound | [quotaAdminModel](../modules/quotaAdminModel.md) |
| Inbound | [iterationService](../modules/iterationService.md) |
| Inbound | [types_iteration](../modules/types_iteration.md) |
| Inbound | [supplierQuota](../modules/supplierQuota.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [QuotaModelIdentity](../entities/QuotaModelIdentity.md) | Interface | 5 | — | The key stays stable when an operator changes the runtime. |
| [QuotaUtilization](../entities/quota_QuotaUtilization.md) | Interface | 12 | `QuotaModelIdentity` | One supplier model's planned utilization in an iteration whose agent rows plan by supplier quota. |
| [SupplierQuotaIssueParams](../entities/SupplierQuotaIssueParams.md) | Interface | 58 | — | The values a finding is worded from: raw numbers and ISO 8601 times, formatted by the reader's locale. |
| [SupplierQuotaIssue](../entities/quota_SupplierQuotaIssue.md) | Interface | 81 | — | A supplier quota finding as planning readiness reports it; money is null for planning readers. |
| [IterationModelTargetUpdate](../entities/quota_IterationModelTargetUpdate.md) | Interface | 113 | — | — |
| [QuotaDecimal](../entities/QuotaDecimal.md) | Type alias | 2 | `string \| number` | Amounts arrive as decimal strings (exact on every database); numbers are accepted too. |
| [SupplierQuotaIssueCode](../entities/SupplierQuotaIssueCode.md) | Type alias | 44 | <pre><code>&#124; &#39;supplier&#95;quota&#95;overcommitted&#39; &#124; &#39;supplier&#95;quota&#95;shared&#95;overcommit&#39;&#10;    &#124; &#39;supplier&#95;quota&#95;drift&#39; &#124; &#39;supplier&#95;quota&#95;unknown&#39;</code></pre> | — |
| [SupplierQuotaMessageKey](../entities/SupplierQuotaMessageKey.md) | Type alias | 49 | `SupplierQuotaIssueCode \| 'supplier_quota_overcommitted_account'` | How a finding is worded: its code, with the over-commitment of the iteration's models together told apart. |
| [SupplierQuotaPercentBase](../entities/SupplierQuotaPercentBase.md) | Type alias | 55 | `'weekly_window'` | What 100% of a finding's quota amounts stands for: one weekly window of a subscription account. Null when the |
