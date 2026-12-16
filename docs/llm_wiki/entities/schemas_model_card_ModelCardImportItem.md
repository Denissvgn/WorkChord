# ModelCardImportItem

**Location:** `backend/app/schemas/model_card.py:322`
**Kind:** Pydantic model
**Bases:** `ModelCardCreate`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

One card of a batch: created when new, replaced when the key exists.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `require_one_precondition` | field | expected_revision | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `create_only` | `bool` | `create_only` | No | No | `False` | strict=True | — | Refuse the item if any card already uses this key. |
| `expected_revision` | `PositiveRevision \| None` | `expected_revision` | No | Yes | `None` | — | — | When the key exists, the revision the batch was prepared against. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `require_one_precondition` | `(value: int \| None, info: ValidationInfo) -> int \| None` | `@field_validator('expected_revision')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportItem (backend/app/schemas/model_card.py)"]
    n1["ModelCardCreate (backend/app/schemas/model_card.py)"]
    n2["backend/app/services/model_card_service.py"]
    n3["backend/tests/test_model_card_explorer_converter.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/model_card_service.md"
    click n3 "../modules/test_model_card_explorer_converter.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 1 | `create_only`, `expected_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ModelCardCreate` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `model_card_service` | import | [model_card_service](../modules/model_card_service.md) | — |
| `test_model_card_explorer_converter` | import | [test_model_card_explorer_converter](../modules/test_model_card_explorer_converter.md) | — |
