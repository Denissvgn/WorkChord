# ModelCardRetire

**Location:** `backend/app/schemas/model_card.py:317`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardRetire` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `PositiveRevision` | `expected_revision` | Yes | No | — | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardRetire (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["retire_model_card (backend/app/routers/agent_catalog.py)"]
    n3["ModelCardService.retire (backend/app/services/model_card_service.py)"]
    n4["test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects (backend/tests/test_projectless_agent_writes.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/agent_catalog.md"
    click n3 "../modules/model_card_service.md"
    click n4 "../modules/test_projectless_agent_writes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `expected_revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `retire_model_card` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService.retire` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
