# SupplierActorSummary

**Location:** `frontend/src/types/supplierQuota.ts:31`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierActorSummary` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `display_name` | `string` | Yes | — | — |
| `enabled` | `boolean` | Yes | — | — |
| `session_limited_until` | `string \| null` | No | — | — |
| `assignment_source` | `'admin' \| 'automatic' \| 'unknown'` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierActorSummary (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/team/QuotaAccountAgents.tsx"]
    n1 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaAccountAgents.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `assignment_source`, `display_name`, `enabled`, `id`, `name`, `session_limited_until` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaAccountAgents` | import | [QuotaAccountAgents](../modules/QuotaAccountAgents.md) | — |
