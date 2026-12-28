# model_card Module

**Path:** `backend/app/schemas/model_card.py`

## Description

Contracts for model cards: what a model is good at, what it costs and how fast it is.

A card is reference material for people choosing a model. It is separate from the
routing catalog and never changes a routing decision; it names the catalog entries
it describes by their catalog key.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.schemas.agent_routing` | `PositiveRevision`, `RoutingKey`, `_normalize_tags` |
| `datetime` | `date`, `datetime` |
| `decimal` | `Decimal` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `StringConstraints`, `PlainSerializer`, `field_validator`, `model_validator`, `ValidationInfo` |
| `re` | `re` |
| `typing` | `Annotated`, `Any`, `Literal`, `Self` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/agent_catalog.py"]
    n2["backend/app/schemas/agent_routing.py"]
    n3["backend/app/schemas/model_card.py"]
    n4["backend/app/services/model_card_service.py"]
    n5["backend/tests/test_model_card_explorer_converter.py"]
    n6["backend/tests/test_model_command_audit.py"]
    n7["backend/tests/test_projectless_agent_writes.py"]
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n3 --> n2
    n4 --> n2
    n4 --> n3
    n5 --> n3
    n6 --> n0
    n6 --> n2
    n6 --> n3
    n6 --> n4
    n7 --> n3
    n7 --> n4
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/agent_catalog.md"
    click n2 "../modules/agent_routing.md"
    click n3 "../modules/schemas_model_card.md"
    click n4 "../modules/model_card_service.md"
    click n5 "../modules/test_model_card_explorer_converter.md"
    click n6 "../modules/test_model_command_audit.md"
    click n7 "../modules/test_projectless_agent_writes.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [agent_catalog](../modules/agent_catalog.md) |
| Inbound | [model_card_service](../modules/model_card_service.md) |
| Inbound | [test_model_card_explorer_converter](../modules/test_model_card_explorer_converter.md) |
| Inbound | [test_model_command_audit](../modules/test_model_command_audit.md) |
| Inbound | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) |
| Outbound | [agent_routing](../modules/agent_routing.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ModelCardState](../entities/ModelCardState.md) | Type alias | 29 | `Literal['active', 'retired']` | — |
| [ModelWeights](../entities/ModelWeights.md) | Type alias | 30 | `Literal['open', 'closed']` | — |
| [BenchmarkSource](../entities/BenchmarkSource.md) | Type alias | 31 | `Literal['independent', 'vendor']` | — |
| [DomainRole](../entities/DomainRole.md) | Type alias | 32 | `Literal['ceiling', 'default', 'subagent', 'open_weights']` | — |
| [_Text](../entities/schemas_model_card_Text.md) | Type alias | 36 | `Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]` | — |
| [_CardPrice](../entities/CardPrice.md) | Type alias | 38 | `Annotated[Decimal, Field(ge=0, max_digits=24, decimal_places=12, allow_inf_nan=False), PlainSerializer(lambda value: format(value.normalize(), 'f'), return_type=str, when_used='json')]` | — |
| [_Domain](../entities/Domain.md) | Type alias | 43 | `Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=80, pattern='^[a-z0-9](?:[a-z0-9 ._/&-]*[a-z0-9])?$')]` | — |
| [_CardModel](../entities/CardModel.md) | Pydantic model | 55 | `BaseModel` | — |
| [ModelPriceCliff](../entities/ModelPriceCliff.md) | Pydantic model | 59 | `_CardModel` | Rates that apply once a request passes a token threshold. |
| [ModelPricing](../entities/ModelPricing.md) | Pydantic model | 68 | `_CardModel` | Prices per million tokens in one currency. |
| [ModelSpeed](../entities/ModelSpeed.md) | Pydantic model | 101 | `_CardModel` | How fast the model answers and how long a typical task takes. |
| [ModelBenchmark](../entities/ModelBenchmark.md) | Pydantic model | 114 | `_CardModel` | — |
| [ModelDomainStrength](../entities/ModelDomainStrength.md) | Pydantic model | 123 | `_CardModel` | — |
| [ModelSource](../entities/ModelSource.md) | Pydantic model | 132 | `_CardModel` | — |
| [_CardFields](../entities/CardFields.md) | Pydantic model | 155 | `_CardModel` | Validators shared by the create and update bodies. |
| [ModelCardCreate](../entities/ModelCardCreate.md) | Pydantic model | 226 | `_CardFields` | A new card. The key is the card's stable name and never changes. |
| [ModelCardUpdate](../entities/ModelCardUpdate.md) | Pydantic model | 283 | `_CardFields` | Replace the named fields of a card. A list is replaced whole; null clears an optional field. |
| [ModelCardRetire](../entities/schemas_model_card_ModelCardRetire.md) | Pydantic model | 318 | `_CardModel` | — |
| [ModelCardImportItem](../entities/schemas_model_card_ModelCardImportItem.md) | Pydantic model | 322 | `ModelCardCreate` | One card of a batch: created when new, replaced when the key exists. |
| [ModelCardImportRequest](../entities/schemas_model_card_ModelCardImportRequest.md) | Pydantic model | 343 | `_CardModel` | — |
| [ModelCardFieldError](../entities/ModelCardFieldError.md) | Pydantic model | 351 | `_CardModel` | — |
| [ModelCardImportRefusal](../entities/ModelCardImportRefusal.md) | Pydantic model | 356 | `_CardModel` | — |
| [ModelCardImportReport](../entities/schemas_model_card_ModelCardImportReport.md) | Pydantic model | 364 | `_CardModel` | — |
| [ModelCardResponse](../entities/ModelCardResponse.md) | Pydantic model | 373 | `_CardModel` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_unique` | `(values: list[Any], label: str) -> list[Any]` | — | — |
