# _CardModel

**Location:** `backend/app/schemas/model_card.py:54`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `_CardModel` in `backend/app/schemas/model_card.py`._

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |
| `from_attributes` | `True` | model_config |
| `allow_inf_nan` | `False` | model_config |

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CardModel (backend/app/schemas/model_card.py)"]
    n1["BaseModel"]
    n2["_CardFields (backend/app/schemas/model_card.py)"]
    n3["ModelBenchmark (backend/app/schemas/model_card.py)"]
    n4["ModelCardFieldError (backend/app/schemas/model_card.py)"]
    n5["ModelCardImportRefusal (backend/app/schemas/model_card.py)"]
    n6["ModelCardImportReport (backend/app/schemas/model_card.py)"]
    n7["ModelCardImportRequest (backend/app/schemas/model_card.py)"]
    n8["ModelCardResponse (backend/app/schemas/model_card.py)"]
    n9["ModelCardRetire (backend/app/schemas/model_card.py)"]
    n10["ModelDomainStrength (backend/app/schemas/model_card.py)"]
    n11["ModelPriceCliff (backend/app/schemas/model_card.py)"]
    n12["ModelPricing (backend/app/schemas/model_card.py)"]
    n13["ModelSource (backend/app/schemas/model_card.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
    click n3 "../modules/schemas_model_card.md"
    click n4 "../modules/schemas_model_card.md"
    click n5 "../modules/schemas_model_card.md"
    click n6 "../modules/schemas_model_card.md"
    click n7 "../modules/schemas_model_card.md"
    click n8 "../modules/schemas_model_card.md"
    click n9 "../modules/schemas_model_card.md"
    click n10 "../modules/schemas_model_card.md"
    click n11 "../modules/schemas_model_card.md"
    click n12 "../modules/schemas_model_card.md"
    click n13 "../modules/schemas_model_card.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `_CardFields` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelBenchmark` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardFieldError` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardImportRefusal` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardImportReport` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardImportRequest` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardResponse` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardRetire` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelDomainStrength` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelPriceCliff` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelPricing` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelSource` | [schemas_model_card](../modules/schemas_model_card.md) |
