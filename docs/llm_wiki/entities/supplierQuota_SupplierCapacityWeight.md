# SupplierCapacityWeight

**Location:** `frontend/src/types/supplierQuota.ts:162`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierCapacityWeight` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `weight_per_hour` | `QuotaDecimal \| null` | No | — | — |
| `source` | `'measured' \| 'person' \| null` | No | — | — |
| `person_weight` | `QuotaDecimal \| null` | No | — | — |
| `suggested_weight_per_hour` | `QuotaDecimal \| null` | No | — | — |
| `sample_count` | `number` | Yes | — | — |
| `samples_required` | `number` | Yes | — | — |
| `subscription_learning` | <pre><code>&#123;&#10;        confidence&#58; &#39;insufficient&#39; &#124; &#39;coarse&#39; &#124; &#39;variable&#39; &#124; &#39;sufficient&#39;&#59;&#10;        active&#95;hours&#58; QuotaDecimal&#59;&#10;        censored&#95;count&#58; number&#59;&#10;        lower&#95;per&#95;hour&#63;&#58; QuotaDecimal &#124; null&#59;&#10;        upper&#95;per&#95;hour&#63;&#58; QuotaDecimal &#124; null&#59;&#10;    &#125; &#124; null</code></pre> | No | — | — |
| `revision` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
*No generated relationships detected.*

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `person_weight`, `revision`, `sample_count`, `samples_required`, `source`, `subscription_learning`, `suggested_weight_per_hour`, `weight_per_hour` |
