# ModelSource

**Location:** `backend/app/schemas/model_card.py:114`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelSource` in `backend/app/schemas/model_card.py`._

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `require_web_url` | field | url | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `title` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]` | `title` | Yes | No | — | StringConstraints(strip_whitespace=True, min_length=1, max_length=255) | — | — |
| `url` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]` | `url` | Yes | No | — | StringConstraints(strip_whitespace=True, min_length=1, max_length=2000) | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `require_web_url` | `(value: str) -> str` | `@field_validator('url')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelSource (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n0 --> n1
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 1 | `title`, `url` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |
