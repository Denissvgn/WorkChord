# ModelCardUpdate

**Location:** `backend/app/schemas/model_card.py:283`
**Kind:** Pydantic model
**Bases:** `_CardFields`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

Replace the named fields of a card. A list is replaced whole; null clears an optional field.

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `require_a_change` | model | — | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `expected_revision` | `PositiveRevision` | `expected_revision` | Yes | No | — | — | — | — |
| `name` | `str \| None` | `name` | No | Yes | `None` | max_length=255 | — | — |
| `provider` | `str \| None` | `provider` | No | Yes | `None` | max_length=120 | — | — |
| `tier_label` | `str \| None` | `tier_label` | No | Yes | `None` | max_length=120 | — | — |
| `api_model_ids` | `list[str] \| None` | `api_model_ids` | No | Yes | `None` | max_length=20 | — | — |
| `weights` | `ModelWeights \| None` | `weights` | No | Yes | `None` | — | — | — |
| `license` | `str \| None` | `license` | No | Yes | `None` | max_length=255 | — | — |
| `pricing` | `ModelPricing \| None` | `pricing` | No | Yes | `None` | — | — | — |
| `context_window` | `int \| None` | `context_window` | No | Yes | `None` | ge=1 | — | — |
| `max_output_tokens` | `int \| None` | `max_output_tokens` | No | Yes | `None` | ge=1 | — | — |
| `knowledge_cutoff` | `date \| None` | `knowledge_cutoff` | No | Yes | `None` | — | — | — |
| `modalities` | `list[str] \| None` | `modalities` | No | Yes | `None` | — | — | — |
| `speed` | `ModelSpeed \| None` | `speed` | No | Yes | `None` | — | — | — |
| `benchmarks` | `list[ModelBenchmark] \| None` | `benchmarks` | No | Yes | `None` | max_length=unknown (MAX_CARD_ITEMS) | — | — |
| `domain_strengths` | `list[ModelDomainStrength] \| None` | `domain_strengths` | No | Yes | `None` | max_length=unknown (MAX_CARD_ITEMS) | — | — |
| `highlights` | `list[str] \| None` | `highlights` | No | Yes | `None` | max_length=20 | — | — |
| `verdict` | `str \| None` | `verdict` | No | Yes | `None` | max_length=4000 | — | — |
| `sources` | `list[ModelSource] \| None` | `sources` | No | Yes | `None` | max_length=30 | — | — |
| `verified_on` | `date \| None` | `verified_on` | No | Yes | `None` | — | — | — |
| `catalog_keys` | `list[RoutingKey] \| None` | `catalog_keys` | No | Yes | `None` | max_length=20 | — | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `require_a_change` | `() -> Self` | `@model_validator(mode='after')` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardUpdate (backend/app/schemas/model_card.py)"]
    n1["_CardFields (backend/app/schemas/model_card.py)"]
    n2["update_model_card (backend/app/routers/agent_catalog.py)"]
    n3["ModelCardService.update (backend/app/services/model_card_service.py)"]
    n4["test_commands_on_one_session_never_share_a_reason_or_correlation (backend/tests/test_model_command_audit.py)"]
    n5["test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects (backend/tests/test_projectless_agent_writes.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/agent_catalog.md"
    click n3 "../modules/model_card_service.md"
    click n4 "../modules/test_model_command_audit.md"
    click n5 "../modules/test_projectless_agent_writes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 1 | `api_model_ids`, `benchmarks`, `catalog_keys`, `context_window`, `domain_strengths`, `expected_revision`, `highlights`, `knowledge_cutoff`, `license`, `max_output_tokens`, `modalities`, `name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardFields` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `update_model_card` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService.update` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `test_commands_on_one_session_never_share_a_reason_or_correlation` | call | [test_model_command_audit](../modules/test_model_command_audit.md) | 2 |
| `test_a_catalog_author_writes_cards_with_the_layer_engaged_on_both_dialects` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
