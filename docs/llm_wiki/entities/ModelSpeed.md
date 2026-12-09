# ModelSpeed

**Location:** `backend/app/schemas/model_card.py:100`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

How fast the model answers and how long a typical task takes.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `require_a_figure` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `output_tokens_per_second` | `float \| None` | `output_tokens_per_second` | No | Yes | `None` | gt=0; le=1000000 | — | — |
| `typical_task_seconds` | `float \| None` | `typical_task_seconds` | No | Yes | `None` | gt=0; le=unknown (86400 * 7) | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `require_a_figure` | `() -> Self` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelSpeed (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n0 --> n1
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 1 | `output_tokens_per_second`, `typical_task_seconds` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |
