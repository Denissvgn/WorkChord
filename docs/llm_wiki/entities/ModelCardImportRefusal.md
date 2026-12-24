# ModelCardImportRefusal

**Location:** `backend/app/schemas/model_card.py:356`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardImportRefusal` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `index` | `int` | `index` | Yes | No | — | — | — | — |
| `key` | `str \| None` | `key` | No | Yes | `None` | — | — | — |
| `code` | `str` | `code` | Yes | No | — | — | — | — |
| `message` | `str` | `message` | Yes | No | — | — | — | — |
| `errors` | `list[ModelCardFieldError]` | `errors` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportRefusal (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["ModelCardService._import_cards (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `code`, `errors`, `index`, `key`, `message` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ModelCardService._import_cards` | call | [model_card_service](../modules/model_card_service.md) | 1 |
