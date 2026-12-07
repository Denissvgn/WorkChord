# ModelCardResponse

**Location:** `backend/app/schemas/model_card.py:333`
**Kind:** Pydantic model
**Bases:** `_CardModel`
**Module:** [schemas_model_card](../modules/schemas_model_card.md)

## Description

_Auto-generated from `ModelCardResponse` in `backend/app/schemas/model_card.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `key` | `str` | `key` | Yes | No | — | — | — | — |
| `name` | `str` | `name` | Yes | No | — | — | — | — |
| `provider` | `str` | `provider` | Yes | No | — | — | — | — |
| `tier_label` | `str \| None` | `tier_label` | No | Yes | `None` | — | — | — |
| `api_model_ids` | `list[str]` | `api_model_ids` | No | No | factory: `list` | — | — | — |
| `weights` | `ModelWeights` | `weights` | Yes | No | — | — | — | — |
| `license` | `str \| None` | `license` | No | Yes | `None` | — | — | — |
| `pricing` | `ModelPricing \| None` | `pricing` | No | Yes | `None` | — | — | — |
| `context_window` | `int \| None` | `context_window` | No | Yes | `None` | — | — | — |
| `max_output_tokens` | `int \| None` | `max_output_tokens` | No | Yes | `None` | — | — | — |
| `knowledge_cutoff` | `date \| None` | `knowledge_cutoff` | No | Yes | `None` | — | — | — |
| `modalities` | `list[str]` | `modalities` | No | No | factory: `list` | — | — | — |
| `speed` | `ModelSpeed \| None` | `speed` | No | Yes | `None` | — | — | — |
| `benchmarks` | `list[ModelBenchmark]` | `benchmarks` | No | No | factory: `list` | — | — | — |
| `domain_strengths` | `list[ModelDomainStrength]` | `domain_strengths` | No | No | factory: `list` | — | — | — |
| `highlights` | `list[str]` | `highlights` | No | No | factory: `list` | — | — | — |
| `verdict` | `str \| None` | `verdict` | No | Yes | `None` | — | — | — |
| `sources` | `list[ModelSource]` | `sources` | No | No | factory: `list` | — | — | — |
| `verified_on` | `date \| None` | `verified_on` | No | Yes | `None` | — | — | — |
| `catalog_keys` | `list[str]` | `catalog_keys` | No | No | factory: `list` | — | — | — |
| `state` | `ModelCardState` | `state` | Yes | No | — | — | — | — |
| `revision` | `PositiveRevision` | `revision` | Yes | No | — | — | — | — |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |
| `retired_at` | `datetime \| None` | `retired_at` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardResponse (backend/app/schemas/model_card.py)"]
    n1["_CardModel (backend/app/schemas/model_card.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["get_model_card (backend/app/routers/agent_catalog.py)"]
    n4["list_model_cards (backend/app/routers/agent_catalog.py)"]
    n5["ModelCardService._response (backend/app/services/model_card_service.py)"]
    n6["ModelCardService.get_card (backend/app/services/model_card_service.py)"]
    n7["ModelCardService.list_cards (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/schemas_model_card.md"
    click n1 "../modules/schemas_model_card.md"
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/agent_catalog.md"
    click n5 "../modules/model_card_service.md"
    click n6 "../modules/model_card_service.md"
    click n7 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_model_card](../modules/schemas_model_card.md) | 0 | `api_model_ids`, `benchmarks`, `catalog_keys`, `context_window`, `created_at`, `domain_strengths`, `highlights`, `id`, `key`, `knowledge_cutoff`, `license`, `max_output_tokens` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CardModel` | [schemas_model_card](../modules/schemas_model_card.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `get_model_card` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `list_model_cards` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `ModelCardService._response` | call | [model_card_service](../modules/model_card_service.md) | 1 |
| `ModelCardService._response` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService.get_card` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
| `ModelCardService.list_cards` | type_reference | [model_card_service](../modules/model_card_service.md) | — |
