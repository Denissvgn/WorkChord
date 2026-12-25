# SupplierQuotaIssue

**Location:** `frontend/src/types/quota.ts:82`
**Kind:** Interface
**Bases:** —
**Module:** [quota](../modules/quota.md)

## Description

A supplier quota finding as planning readiness reports it; money is null for planning readers.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `code` | `SupplierQuotaIssueCode` | Yes | — | — |
| `message_key` | `SupplierQuotaMessageKey` | Yes | — | — |
| `params` | `SupplierQuotaIssueParams` | Yes | — | — |
| `message` | `string` | No | — | — |
| `account_id` | `number` | Yes | — | — |
| `account_key` | `string` | Yes | — | — |
| `account_name` | `string` | Yes | — | — |
| `catalog_key` | `string \| null` | No | — | — |
| `quota_unit` | `'percent' \| 'cost'` | Yes | — | — |
| `percent_base` | `SupplierQuotaPercentBase \| null` | No | — | — |
| `currency` | `string \| null` | No | — | — |
| `planned_hours` | `number \| null` | No | — | — |
| `available_hours` | `number \| null` | No | — | — |
| `planned_units` | `number \| null` | No | — | — |
| `available_units` | `number \| null` | No | — | — |
| `planned_percent` | `number \| null` | No | — | — |
| `reason` | `string \| null` | No | — | — |
| `window_key` | `string \| null` | No | — | — |
| `instance_resets_at` | `string \| null` | No | — | — |
| `iterations` | <pre><code>Array&#60;&#123;&#10;        iteration&#95;id&#58; number&#59; name&#58; string&#59; start&#95;date&#58; string&#59; end&#95;date&#58; string&#59;&#10;        is&#95;current&#58; boolean&#59; planned&#95;units&#63;&#58; number &#124; null&#59;&#10;    &#125;&#62;</code></pre> | No | — | — |
| `hidden_iteration_count` | `number` | No | — | — |
| `tasks_at_risk` | <pre><code>Array&#60;QuotaModelIdentity &#38; &#123;&#10;        task&#95;id&#58; number&#59; title&#58; string&#59; start&#95;date&#58; string&#59; planned&#95;units&#63;&#58; number &#124; null&#59;&#10;    &#125;&#62;</code></pre> | No | — | — |
| `observation` | `import('./supplierQuota').QuotaObservation \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaIssue (frontend/src/types/quota.ts)"]
    n1["CapacitySection (frontend/src/components/capacity/CapacitySection.tsx)"]
    n2["frontend/src/components/capacity/QuotaCapacity.test.tsx"]
    n3["QuotaUtilizationPanel (frontend/src/components/capacity/QuotaUtilizationPanel.tsx)"]
    n4["frontend/src/types/iteration.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/quota.md"
    click n1 "../modules/CapacitySection.md"
    click n2 "../modules/QuotaCapacity.test.md"
    click n3 "../modules/QuotaUtilizationPanel.md"
    click n4 "../modules/types_iteration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | `account_id`, `account_key`, `account_name`, `available_hours`, `available_units`, `catalog_key`, `code`, `currency`, `hidden_iteration_count`, `instance_resets_at`, `iterations`, `message` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacitySection` | type_reference | [CapacitySection](../modules/CapacitySection.md) | — |
| `QuotaCapacity.test` | import | [QuotaCapacity.test](../modules/QuotaCapacity.test.md) | — |
| `QuotaUtilizationPanel` | type_reference | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) | — |
| `iteration` | import | [types_iteration](../modules/types_iteration.md) | — |
