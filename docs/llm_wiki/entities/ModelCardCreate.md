# ModelCardCreate

**Location:** `backend/app/schemas/model_card.py:226`
**Kind:** Pydantic model
**Bases:** `_CardFields`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

A new card. The key is the card's stable name and never changes.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `check_limits` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `key` | `RoutingKey` | `key` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | max_length=255 | — | — |
| `provider` | `str` | `provider` | Yes | No | — | max_length=120 | — | — |
| `tier_label` | `str \| None` | `tier_label` | No | Yes | `None` | max_length=120 | — | — |
| `api_model_ids` | `list[str]` | `api_model_ids` | No | No | factory: `list` | max_length=20 | — | — |
| `weights` | `ModelWeights` | `weights` | No | No | `'closed'` | — | — | — |
| `license` | `str \| None` | `license` | No | Yes | `None` | max_length=255 | — | — |
| `pricing` | `ModelPricing \| None` | `pricing` | No | Yes | `None` | — | — | — |
| `context_window` | `int \| None` | `context_window` | No | Yes | `None` | ge=1 | — | — |
| `max_output_tokens` | `int \| None` | `max_output_tokens` | No | Yes | `None` | ge=1 | — | — |
| `knowledge_cutoff` | `date \| None` | `knowledge_cutoff` | No | Yes | `None` | — | — | — |
| `modalities` | `list[str]` | `modalities` | No | No | factory: `list` | — | — | — |
| `speed` | `ModelSpeed \| None` | `speed` | No | Yes | `None` | — | — | — |
| `benchmarks` | `list[ModelBenchmark]` | `benchmarks` | No | No | factory: `list` | max_length=unknown (MAX_CARD_ITEMS) | — | — |
| `domain_strengths` | `list[ModelDomainStrength]` | `domain_strengths` | No | No | factory: `list` | max_length=unknown (MAX_CARD_ITEMS) | — | — |
| `highlights` | `list[str]` | `highlights` | No | No | factory: `list` | max_length=20 | — | — |
| `verdict` | `str \| None` | `verdict` | No | Yes | `None` | max_length=4000 | — | — |
| `sources` | `list[ModelSource]` | `sources` | No | No | factory: `list` | max_length=30 | — | — |
| `verified_on` | `date \| None` | `verified_on` | No | Yes | `None` | — | — | — |
| `catalog_keys` | `list[RoutingKey]` | `catalog_keys` | No | No | factory: `list` | max_length=20 | — | Routing catalog keys this card describes; each must exist. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check_limits` | `() -> Self` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardCreate (backend/app/schemas/model_card.py)"]
    n1["_CardFields (backend/app/schemas/model_card.py)"]
    n2["ModelCardImportItem (backend/app/schemas/model_card.py)"]
    n3["backend/app/mcp_agent_tools.py"]
    n4["create_model_card (backend/app/routers/agent_catalog.py)"]
    n5["ModelCardService.create (backend/app/services/model_card_service.py)"]
    n6["backend/tests/test_model_command_audit.py"]
    n7["test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects (backend/tests/test_projectless_agent_writes.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/schemas_model_card.md"
    click n3 "../modules/mcp_agent_tools.md"
    click n4 "../modules/agent_catalog.md"
    click n5 "../modules/model_card_service.md"
    click n6 "../modules/test_model_command_audit.md"
    click n7 "../modules/test_projectless_agent_writes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 1 | `api_model_ids`, `benchmarks`, `catalog_keys`, `context_window`, `domain_strengths`, `highlights`, `key`, `knowledge_cutoff`, `license`, `max_output_tokens`, `modalities`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardFields` | [schemas_model_card](../modules/schemas_model_card.md) |
| Subclass | `ModelCardImportItem` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `create_model_card` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService.create` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `test_model_command_audit` | import | [test_model_command_audit](../modules/test_model_command_audit.md) | — |
| `test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
