# SupplierCapacity

**Location:** `frontend/src/types/agent.ts:227`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `SupplierCapacity` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `status` | `'available' \| 'learning' \| 'unknown'` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |
| `binding_window` | `string \| null` | No | — | — |
| `available_hours` | `string \| number \| null` | No | — | — |
| `windows` | `SupplierCapacityWindow[]` | No | — | — |
| `observation` | `import('./supplierQuota').QuotaObservation \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SupplierCapacity (frontend/src/types/agent.ts)"]
    n1["capacityFigures (frontend/src/components/team/modelCardsModel.ts)"]
    n1 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/modelCardsModel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `available_hours`, `binding_window`, `observation`, `reason`, `status`, `windows` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `capacityFigures` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
