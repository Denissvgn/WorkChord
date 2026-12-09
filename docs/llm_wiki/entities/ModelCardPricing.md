# ModelCardPricing

**Location:** `frontend/src/types/agent.ts:242`
**Kind:** Interface
**Bases:** —
**Module:** [types_agent](../modules/types_agent.md)

## Description

_Auto-generated from `ModelCardPricing` in `frontend/src/types/agent.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `currency` | `string` | Yes | — | — |
| `input_per_million` | `string` | Yes | — | — |
| `output_per_million` | `string` | Yes | — | — |
| `cached_input_per_million` | `string \| null` | No | — | — |
| `effective_date` | `string \| null` | No | — | — |
| `effective_until` | `string \| null` | No | — | — |
| `cliffs` | `ModelCardPriceCliff[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardPricing (frontend/src/types/agent.ts)"]
    n1["formatPrice (frontend/src/components/team/modelCardsModel.ts)"]
    n2["isPriceExpired (frontend/src/components/team/modelCardsModel.ts)"]
    n3["frontend/src/components/team/ModelCardsView.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_agent.md"
    click n1 "../modules/modelCardsModel.md"
    click n2 "../modules/modelCardsModel.md"
    click n3 "../modules/ModelCardsView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_agent](../modules/types_agent.md) | 0 | `cached_input_per_million`, `cliffs`, `currency`, `effective_date`, `effective_until`, `input_per_million`, `output_per_million` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `formatPrice` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `isPriceExpired` | type_reference | [modelCardsModel](../modules/modelCardsModel.md) | — |
| `ModelCardsView` | import | [ModelCardsView](../modules/ModelCardsView.md) | — |
