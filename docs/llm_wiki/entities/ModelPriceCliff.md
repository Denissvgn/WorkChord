# ModelPriceCliff

**Location:** `backend/app/schemas/model_card.py:58`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

Rates that apply once a request passes a token threshold.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `threshold_tokens` | `int` | `threshold_tokens` | Yes | No | — | ge=1 | — | Input tokens above which the rates below apply. |
| `input_per_million` | `_CardPrice` | `input_per_million` | Yes | No | — | — | — | — |
| `output_per_million` | `_CardPrice` | `output_per_million` | Yes | No | — | — | — | — |
| `cached_input_per_million` | `_CardPrice \| None` | `cached_input_per_million` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelPriceCliff (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["ModelPricing.order_cliffs (backend/app/schemas/model_card.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `cached_input_per_million`, `input_per_million`, `output_per_million`, `threshold_tokens` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelPricing.order_cliffs` | type_reference | [schemas_model_card](../modules/schemas_model_card.md) | — |
