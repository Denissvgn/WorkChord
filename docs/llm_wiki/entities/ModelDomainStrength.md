# ModelDomainStrength

**Location:** `backend/app/schemas/model_card.py:122`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelDomainStrength` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `domain` | `_Domain` | `domain` | Yes | No | — | — | — | — |
| `title` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)] \| None` | `title` | No | Yes | `None` | — | — | A readable name for the domain; the domain key stays the filter value. |
| `role` | `DomainRole` | `role` | Yes | No | — | — | — | — |
| `note` | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)] \| None` | `note` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelDomainStrength (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["_CardFields.validate_strengths (backend/app/schemas/model_card.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `domain`, `note`, `role`, `title` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_CardFields.validate_strengths` | type_reference | [schemas_model_card](../modules/schemas_model_card.md) | — |
