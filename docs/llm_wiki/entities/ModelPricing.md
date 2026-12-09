# ModelPricing

**Location:** `backend/app/schemas/model_card.py:67`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

Prices per million tokens in one currency.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `order_cliffs` | field | cliffs | after | — |
| `check_window` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `currency` | `str` | `currency` | No | No | `'USD'` | pattern='^[A-Z]{3}$' | — | — |
| `input_per_million` | `_CardPrice` | `input_per_million` | Yes | No | — | — | — | — |
| `output_per_million` | `_CardPrice` | `output_per_million` | Yes | No | — | — | — | — |
| `cached_input_per_million` | `_CardPrice \| None` | `cached_input_per_million` | No | Yes | `None` | — | — | — |
| `effective_date` | `date \| None` | `effective_date` | No | Yes | `None` | — | — | — |
| `effective_until` | `date \| None` | `effective_until` | No | Yes | `None` | — | — | Last day these prices apply, such as the end of a promotion; null when no end is known. |
| `cliffs` | `list[ModelPriceCliff]` | `cliffs` | No | No | factory: `list` | max_length=10 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `order_cliffs` | `(value: list[ModelPriceCliff]) -> list[ModelPriceCliff]` | `@field_validator('cliffs')`, `@classmethod` | — |
| `check_window` | `() -> Self` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelPricing (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n0 --> n1
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 2 | `cached_input_per_million`, `cliffs`, `currency`, `effective_date`, `effective_until`, `input_per_million`, `output_per_million` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |
