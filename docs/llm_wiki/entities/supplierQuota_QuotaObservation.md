# QuotaObservation

**Location:** `frontend/src/types/supplierQuota.ts:7`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

How far the recorded quota evidence can be trusted for a start. Only `current` and `not_applicable` allow one.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `state` | `'current' \| 'expired' \| 'reset' \| 'unavailable' \| 'exhausted' \| 'paused' \| 'not_applicable' \| 'restricted'` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |
| `confidence` | `'measured' \| 'person' \| 'estimated' \| 'assumed' \| 'booked' \| 'none'` | Yes | — | — |
| `source` | `SupplierWindowSource \| null` | Yes | — | — |
| `observed_at` | `string \| null` | Yes | — | — |
| `age_seconds` | `number \| null` | Yes | — | — |
| `expires_at` | `string \| null` | Yes | — | — |
| `resets_at` | `string \| null` | Yes | — | — |
| `window_key` | `string \| null` | Yes | — | — |
| `revision` | `number \| null` | Yes | — | — |
| `next_action` | `'none' \| 'report_reading' \| 'wait_for_reset' \| 'wait_for_session' \| 'link_account' \| 'review_cost_limit'` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaObservation (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/capacity/QuotaReading.states.test.tsx"]
    n2["frontend/src/components/capacity/QuotaReading.test.tsx"]
    n3["frontend/src/components/capacity/QuotaReading.tsx"]
    n4["frontend/src/components/team/QuotaAdministration.test.tsx"]
    n5["readingDeadline (frontend/src/features/quotaReading.ts)"]
    n6["readingRule (frontend/src/features/quotaReading.ts)"]
    n7["useQuotaReadingClock (frontend/src/features/quotaReading.ts)"]
    n8["frontend/src/pages/PlanPage.test.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaReading.states.test.md"
    click n2 "../modules/QuotaReading.test.md"
    click n3 "../modules/frontend_src_components_capacity_QuotaReading.md"
    click n4 "../modules/QuotaAdministration.test.md"
    click n5 "../modules/frontend_src_features_quotaReading.md"
    click n6 "../modules/frontend_src_features_quotaReading.md"
    click n7 "../modules/frontend_src_features_quotaReading.md"
    click n8 "../modules/PlanPage.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `age_seconds`, `confidence`, `expires_at`, `next_action`, `observed_at`, `reason`, `resets_at`, `revision`, `source`, `state`, `window_key` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaReading.states.test` | import | [QuotaReading.states.test](../modules/QuotaReading.states.test.md) | — |
| `QuotaReading.test` | import | [QuotaReading.test](../modules/QuotaReading.test.md) | — |
| `QuotaReading` | import | [frontend_src_components_capacity_QuotaReading](../modules/frontend_src_components_capacity_QuotaReading.md) | — |
| `QuotaAdministration.test` | import | [QuotaAdministration.test](../modules/QuotaAdministration.test.md) | — |
| `readingDeadline` | type_reference | [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md) | — |
| `readingRule` | type_reference | [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md) | — |
| `useQuotaReadingClock` | type_reference | [frontend_src_features_quotaReading](../modules/frontend_src_features_quotaReading.md) | — |
| `PlanPage.test` | import | [PlanPage.test](../modules/PlanPage.test.md) | — |
