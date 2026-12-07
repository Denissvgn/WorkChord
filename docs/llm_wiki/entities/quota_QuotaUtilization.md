# QuotaUtilization

**Location:** `frontend/src/types/quota.ts:5`
**Kind:** Interface
**Bases:** —
**Module:** [quota](../modules/quota.md)

## Description

One supplier model's planned utilization in an iteration whose agent rows plan by supplier quota.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `account_id` | `number` | Yes | — | — |
| `account_key` | `string` | Yes | — | — |
| `account_name` | `string` | Yes | — | — |
| `account_kind` | `'subscription' \| 'api'` | Yes | — | — |
| `quota_unit` | `'percent' \| 'cost'` | Yes | — | — |
| `currency` | `string \| null` | No | — | — |
| `catalog_entry_id` | `number` | Yes | — | — |
| `catalog_key` | `string` | Yes | — | — |
| `team_member_ids` | `number[]` | Yes | — | — |
| `status` | `'available' \| 'unknown'` | Yes | — | — |
| `reason` | `string \| null` | No | — | — |
| `target_percent` | `QuotaDecimal` | Yes | — | — |
| `target_source` | `'iteration' \| 'default'` | Yes | — | — |
| `target_revision` | `number \| null` | No | — | — |
| `utilization_percent` | `QuotaDecimal` | Yes | — | — |
| `weight_per_hour` | `QuotaDecimal \| null` | No | — | — |
| `binding_window` | `string \| null` | No | — | — |
| `projected_units` | `QuotaDecimal \| null` | No | — | — |
| `allotment_units` | `QuotaDecimal \| null` | No | — | — |
| `capacity_hours` | `QuotaDecimal \| null` | No | — | — |
| `available_units` | `QuotaDecimal \| null` | No | — | — |
| `available_hours` | `QuotaDecimal \| null` | No | — | — |
| `planned_hours` | `QuotaDecimal` | Yes | — | — |
| `planned_units` | `QuotaDecimal \| null` | No | — | — |
| `planned_percent` | `QuotaDecimal \| null` | No | — | — |
| `unknown_effort_task_count` | `number` | Yes | — | — |
| `pace_hours` | `QuotaDecimal` | Yes | — | — |
| `limited_by` | `'quota' \| 'pace' \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaUtilization (frontend/src/types/quota.ts)"]
    n1["CapacitySection (frontend/src/components/capacity/CapacitySection.tsx)"]
    n2["CapacityTable (frontend/src/components/capacity/CapacityTable.tsx)"]
    n3["frontend/src/components/capacity/QuotaCapacity.test.tsx"]
    n4["accountShare (frontend/src/components/capacity/quotaPlanning.ts)"]
    n5["currentEffect (frontend/src/components/capacity/quotaPlanning.ts)"]
    n6["effectAtTarget (frontend/src/components/capacity/quotaPlanning.ts)"]
    n7["quotaByMember (frontend/src/components/capacity/quotaPlanning.ts)"]
    n8["quotaKey (frontend/src/components/capacity/quotaPlanning.ts)"]
    n9["QuotaTargetEditor (frontend/src/components/capacity/QuotaTargetEditor.tsx)"]
    n10["QuotaUtilizationPanel (frontend/src/components/capacity/QuotaUtilizationPanel.tsx)"]
    n11["frontend/src/components/capacity/TeamList.tsx"]
    n12["frontend/src/types/iteration.ts"]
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
    click n0 "../modules/quota.md"
    click n1 "../modules/CapacitySection.md"
    click n2 "../modules/CapacityTable.md"
    click n3 "../modules/QuotaCapacity.test.md"
    click n4 "../modules/quotaPlanning.md"
    click n5 "../modules/quotaPlanning.md"
    click n6 "../modules/quotaPlanning.md"
    click n7 "../modules/quotaPlanning.md"
    click n8 "../modules/quotaPlanning.md"
    click n9 "../modules/QuotaTargetEditor.md"
    click n10 "../modules/QuotaUtilizationPanel.md"
    click n11 "../modules/TeamList.md"
    click n12 "../modules/types_iteration.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | `account_id`, `account_key`, `account_kind`, `account_name`, `allotment_units`, `available_hours`, `available_units`, `binding_window`, `capacity_hours`, `catalog_entry_id`, `catalog_key`, `currency` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacitySection` | type_reference | [CapacitySection](../modules/CapacitySection.md) | — |
| `CapacityTable` | type_reference | [CapacityTable](../modules/CapacityTable.md) | — |
| `QuotaCapacity.test` | import | [QuotaCapacity.test](../modules/QuotaCapacity.test.md) | — |
| `accountShare` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `currentEffect` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `effectAtTarget` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `quotaByMember` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `quotaKey` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `QuotaTargetEditor` | type_reference | [QuotaTargetEditor](../modules/QuotaTargetEditor.md) | — |
| `QuotaUtilizationPanel` | type_reference | [QuotaUtilizationPanel](../modules/QuotaUtilizationPanel.md) | — |
| `TeamList` | import | [TeamList](../modules/TeamList.md) | — |
| `iteration` | import | [types_iteration](../modules/types_iteration.md) | — |
