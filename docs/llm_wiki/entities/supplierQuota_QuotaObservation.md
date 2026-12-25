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
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `age_seconds`, `confidence`, `expires_at`, `next_action`, `observed_at`, `reason`, `resets_at`, `revision`, `source`, `state`, `window_key` |
