# ModelCardFieldError

**Location:** `backend/app/schemas/model_card.py:311`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardFieldError` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `field` | `str` | `field` | Yes | No | — | — | — | — |
| `message` | `str` | `message` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardFieldError (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["ModelCardService._field_errors (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `field`, `message` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCardService._field_errors` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `ModelCardService._field_errors` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
