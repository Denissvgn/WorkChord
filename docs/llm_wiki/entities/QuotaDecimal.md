# QuotaDecimal

**Location:** `frontend/src/types/quota.ts:2`
**Kind:** Type alias
**Bases:** —
**Module:** [quota](../modules/quota.md)
**Target:**

```typescript
string | number
```

## Description

Amounts arrive as decimal strings (exact on every database); numbers are accepted too.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaDecimal (frontend/src/types/quota.ts)"]
    n1["quotaNumber (frontend/src/components/capacity/quotaPlanning.ts)"]
    n2["toNumber (frontend/src/components/team/quotaAdminModel.ts)"]
    n3["frontend/src/types/supplierQuota.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/quota.md"
    click n1 "../modules/quotaPlanning.md"
    click n2 "../modules/quotaAdminModel.md"
    click n3 "../modules/supplierQuota.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `quotaNumber` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `toNumber` | type_reference | [quotaAdminModel](../modules/quotaAdminModel.md) | — |
| `supplierQuota` | import | [supplierQuota](../modules/supplierQuota.md) | — |
