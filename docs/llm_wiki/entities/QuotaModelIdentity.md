# QuotaModelIdentity

**Location:** `frontend/src/types/quota.ts:5`
**Kind:** Interface
**Bases:** —
**Module:** [quota](../modules/quota.md)

## Description

The key stays stable when an operator changes the runtime.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `catalog_key` | `string` | Yes | — | — |
| `configured_model_alias` | `string \| null` | No | — | — |
| `effort` | `import('./agent').ModelEffort \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaModelIdentity (frontend/src/types/quota.ts)"]
    n1["QuotaUtilization (frontend/src/types/quota.ts)"]
    n2["quotaModelName (frontend/src/components/team/quotaAdminModel.ts)"]
    n3["frontend/src/types/supplierQuota.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/quota.md"
    click n1 "../modules/quota.md"
    click n2 "../modules/quotaAdminModel.md"
    click n3 "../modules/supplierQuota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | `catalog_key`, `configured_model_alias`, `effort` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `QuotaUtilization` | [quota](../modules/quota.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `quotaModelName` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `supplierQuota` | import | [supplierQuota](../modules/supplierQuota.md) | — |
