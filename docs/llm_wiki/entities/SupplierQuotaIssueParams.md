# SupplierQuotaIssueParams

**Location:** `frontend/src/types/quota.ts:52`
**Kind:** Interface
**Bases:** —
**Module:** [quota](../modules/quota.md)

## Description

The values a finding is worded from: raw numbers and ISO 8601 times, formatted by the reader's locale.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `supplier` | `string` | Yes | — | — |
| `quota_unit` | `'percent' \| 'cost'` | Yes | — | — |
| `percent_base` | `SupplierQuotaPercentBase \| null` | No | — | — |
| `currency` | `string \| null` | No | — | — |
| `model` | `string \| null` | No | — | — |
| `planned_hours` | `number \| null` | No | — | — |
| `available_hours` | `number \| null` | No | — | — |
| `planned_units` | `number \| null` | No | — | — |
| `available_units` | `number \| null` | No | — | — |
| `planned_percent` | `number \| null` | No | — | — |
| `target_percent` | `number \| null` | No | — | — |
| `utilization_percent` | `number \| null` | No | — | — |
| `window` | `string \| null` | No | — | — |
| `resets_at` | `string \| null` | No | — | — |
| `iterations` | `string[]` | No | — | — |
| `hidden_iteration_count` | `number` | No | — | — |
| `task_ids` | `number[]` | No | — | — |
| `reason` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierQuotaIssueParams (frontend/src/types/quota.ts)"]
    n1["frontend/src/components/capacity/QuotaUtilizationPanel.tsx"]
    n1 --> n0
    click n0 "../modules/quota.md"
    click n1 "../modules/QuotaUtilizationPanel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | `available_hours`, `available_units`, `currency`, `hidden_iteration_count`, `iterations`, `model`, `percent_base`, `planned_hours`, `planned_percent`, `planned_units`, `quota_unit`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaUtilizationPanel` | import | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) | — |
