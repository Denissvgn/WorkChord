# ProfileSupplierQuota

**Location:** `frontend/src/types/supplierQuota.ts:198`
**Kind:** Interface
**Bases:** —
**Module:** [supplierQuota](../modules/supplierQuota.md)

## Description

The quota an agent profile plans by, as the profile capacity read states it.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_id` | `number` | Yes | — | — |
| `account_id` | `number` | Yes | — | — |
| `catalog_key` | `string` | Yes | — | — |
| `observation` | `QuotaObservation \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ProfileSupplierQuota (frontend/src/types/supplierQuota.ts)"]
    n1["frontend/src/components/tasks/PersonCapacity.tsx"]
    n2["frontend/src/services/teamService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/supplierQuota.md"
    click n1 "../modules/PersonCapacity.md"
    click n2 "../modules/teamService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [supplierQuota](../modules/supplierQuota.md) | 0 | `account_id`, `actor_id`, `catalog_key`, `observation` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PersonCapacity` | import | [PersonCapacity](../modules/PersonCapacity.md) | — |
| `teamService` | import | [teamService](../modules/teamService.md) | — |
