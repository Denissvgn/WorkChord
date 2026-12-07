# QuotaEffect

**Location:** `frontend/src/components/capacity/quotaPlanning.ts:14`
**Kind:** Interface
**Bases:** —
**Module:** [quotaPlanning](../modules/quotaPlanning.md)

## Description

_Auto-generated from `QuotaEffect` in `frontend/src/components/capacity/quotaPlanning.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `capacityHours` | `number` | Yes | — | — |
| `availableHours` | `number` | Yes | — | — |
| `plannedHours` | `number` | Yes | — | — |
| `overHours` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaEffect (frontend/src/components/capacity/quotaPlanning.ts)"]
    n1["currentEffect (frontend/src/components/capacity/quotaPlanning.ts)"]
    n2["effectAtTarget (frontend/src/components/capacity/quotaPlanning.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/quotaPlanning.md"
    click n1 "../modules/quotaPlanning.md"
    click n2 "../modules/quotaPlanning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quotaPlanning](../modules/quotaPlanning.md) | 0 | `availableHours`, `capacityHours`, `overHours`, `plannedHours` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `currentEffect` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
| `effectAtTarget` | type_reference | [quotaPlanning](../modules/quotaPlanning.md) | — |
