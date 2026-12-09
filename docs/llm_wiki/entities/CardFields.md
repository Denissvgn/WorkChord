# _CardFields

**Location:** `backend/app/schemas/model_card.py:154`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

Validators shared by the create and update bodies.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `normalize_modalities` | field | modalities | after | check_fields=False |
| `validate_model_ids` | field | api_model_ids | after | check_fields=False |
| `validate_benchmarks` | field | benchmarks | after | check_fields=False |
| `validate_strengths` | field | domain_strengths | after | check_fields=False |
| `validate_highlights` | field | highlights | after | check_fields=False |
| `validate_catalog_keys` | field | catalog_keys | after | check_fields=False |
| `strip_text` | field | name, provider, tier_label, license, verdict | after | check_fields=False |

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `normalize_modalities` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('modalities', check_fields=False)`, `@classmethod` | — |
| `validate_model_ids` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('api_model_ids', check_fields=False)`, `@classmethod` | — |
| `validate_benchmarks` | `(value: list[ModelBenchmark] \| None) -> list[ModelBenchmark] \| None` | `@field_validator('benchmarks', check_fields=False)`, `@classmethod` | — |
| `validate_strengths` | `(value: list[ModelDomainStrength] \| None) -> list[ModelDomainStrength] \| None` | `@field_validator('domain_strengths', check_fields=False)`, `@classmethod` | — |
| `validate_highlights` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('highlights', check_fields=False)`, `@classmethod` | — |
| `validate_catalog_keys` | `(value: list[str] \| None) -> list[str] \| None` | `@field_validator('catalog_keys', check_fields=False)`, `@classmethod` | — |
| `strip_text` | `(value: str \| None) -> str \| None` | `@field_validator('name', 'provider', 'tier_label', 'license', 'verdict', check_fields=False)`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CardFields (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["ModelCardCreate (backend/app/schemas/model_card.py)"]
    n3["ModelCardUpdate (backend/app/schemas/model_card.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
    click n3 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 7 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardCreate` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardUpdate` | [schemas_model_card](../modules/schemas_model_card.md) |
