# QuotaReview

**Location:** `frontend/src/types/iteration.ts:114`
**Kind:** Interface
**Bases:** —
**Module:** [types_iteration](../modules/types_iteration.md)

## Description

_Auto-generated from `QuotaReview` in `frontend/src/types/iteration.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `digest` | `string` | Yes | — | — |
| `at_risk_task_ids` | `number[]` | Yes | — | — |
| `observed_at` | `string` | Yes | — | — |
| `expires_at` | `string` | Yes | — | — |
| `allowed_task_id` | `number \| null` | Yes | — | — |
| `allowed_task_version` | `number \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaReview (frontend/src/types/iteration.ts)"]
    n1["CapacitySection (frontend/src/components/capacity/CapacitySection.tsx)"]
    n2["QuotaReviewPanel (frontend/src/components/capacity/QuotaReviewPanel.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_iteration.md"
    click n1 "../modules/CapacitySection.md"
    click n2 "../modules/QuotaReviewPanel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_iteration](../modules/types_iteration.md) | 0 | `allowed_task_id`, `allowed_task_version`, `at_risk_task_ids`, `digest`, `expires_at`, `observed_at` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacitySection` | type_reference | [CapacitySection](../modules/CapacitySection.md) | — |
| `QuotaReviewPanel` | type_reference | [QuotaReviewPanel](../modules/QuotaReviewPanel.md) | — |
