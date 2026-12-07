# SupplierWindow

**Location:** `frontend/src/types/supplierQuota.ts:23`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

_Auto-generated from `SupplierWindow` in `frontend/src/types/supplierQuota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `key` | `string` | Yes | — | — |
| `applies_to` | `string[]` | Yes | — | — |
| `limit` | `QuotaDecimal \| null` | No | — | — |
| `revision` | `number` | Yes | — | — |
| `state` | `SupplierWindowState \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierWindow (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/team/QuotaAccountPanel.tsx"]
    n2["monthWindow (frontend/src/components/team/quotaAdminModel.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/QuotaAccountPanel.md"
    click n2 "../modules/quotaAdminModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `applies_to`, `key`, `limit`, `revision`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `QuotaAccountPanel` | import | [QuotaAccountPanel](../modules/QuotaAccountPanel.md) | — |
| `monthWindow` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
