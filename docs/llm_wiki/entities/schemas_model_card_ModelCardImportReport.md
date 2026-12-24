# ModelCardImportReport

**Location:** `backend/app/schemas/model_card.py:364`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardImportReport` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `dry_run` | `bool` | `dry_run` | Yes | No | — | — | — | — |
| `created` | `list[str]` | `created` | No | No | factory: `list` | — | — | — |
| `updated` | `list[str]` | `updated` | No | No | factory: `list` | — | — | — |
| `unchanged` | `list[str]` | `unchanged` | No | No | factory: `list` | — | — | — |
| `refused` | `list[ModelCardImportRefusal]` | `refused` | No | No | factory: `list` | — | — | — |
| `audit_event_ids` | `list[int]` | `audit_event_ids` | No | No | factory: `list` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardImportReport (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["import_model_cards (backend/app/routers/agent_catalog.py)"]
    n3["ModelCardService._import_cards (backend/app/services/model_card_service.py)"]
    n4["ModelCardService.import_cards (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/agent_catalog.md"
    click n3 "../modules/model_card_service.md"
    click n4 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `audit_event_ids`, `created`, `dry_run`, `refused`, `unchanged`, `updated` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `import_model_cards` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService._import_cards` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `ModelCardService._import_cards` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService.import_cards` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
