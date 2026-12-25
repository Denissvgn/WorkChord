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
    n0["frontend"]
    n1["frontend/src/types/quota.ts"]
    n0 --> n1
    click n1 "../modules/quota.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (13) |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [QuotaModelIdentity](../entities/QuotaModelIdentity.md) | Interface | 5 | — | The key stays stable when an operator changes the runtime. |
| [QuotaUtilization](../entities/quota_QuotaUtilization.md) | Interface | 12 | `QuotaModelIdentity` | One supplier model's planned utilization in an iteration whose agent rows plan by supplier quota. |
| [SupplierQuotaIssueParams](../entities/SupplierQuotaIssueParams.md) | Interface | 59 | — | The values a finding is worded from: raw numbers and ISO 8601 times, formatted by the reader's locale. |
| [SupplierQuotaIssue](../entities/quota_SupplierQuotaIssue.md) | Interface | 82 | — | A supplier quota finding as planning readiness reports it; money is null for planning readers. |
| [IterationModelTargetUpdate](../entities/quota_IterationModelTargetUpdate.md) | Interface | 115 | — | — |
| [QuotaDecimal](../entities/QuotaDecimal.md) | Type alias | 2 | `string \| number` | Amounts arrive as decimal strings (exact on every database); numbers are accepted too. |
| [SupplierQuotaIssueCode](../entities/SupplierQuotaIssueCode.md) | Type alias | 45 | <pre><code>&#124; &#39;supplier&#95;quota&#95;overcommitted&#39; &#124; &#39;supplier&#95;quota&#95;shared&#95;overcommit&#39;&#10;    &#124; &#39;supplier&#95;quota&#95;drift&#39; &#124; &#39;supplier&#95;quota&#95;unknown&#39;</code></pre> | — |
| [SupplierQuotaMessageKey](../entities/SupplierQuotaMessageKey.md) | Type alias | 50 | `SupplierQuotaIssueCode \| 'supplier_quota_overcommitted_account'` | How a finding is worded: its code, with the over-commitment of the iteration's models together told apart. |
| [SupplierQuotaPercentBase](../entities/SupplierQuotaPercentBase.md) | Type alias | 56 | `'weekly_window'` | What 100% of a finding's quota amounts stands for: one weekly window of a subscription account. Null when the |
