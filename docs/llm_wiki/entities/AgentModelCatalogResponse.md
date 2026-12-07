# AgentModelCatalogResponse

**Location:** `backend/app/schemas/agent_routing.py:428`
**Kind:** Pydantic model
**Bases:** `AgentModelCatalogFields`
**Module:** [agent_routing](../modules/agent_routing.md)

## Description

Persisted catalog projection.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `id` | `int` | `id` | Yes | No | — | — | — | — |
| `model_cards` | `list[AgentModelCardReference]` | `model_cards` | No | No | factory: `list` | — | — | Model cards linked to this entry by catalog key; filled on catalog reads. |
| `created_at` | `datetime` | `created_at` | Yes | No | — | — | — | — |
| `updated_at` | `datetime` | `updated_at` | Yes | No | — | — | — | — |
| `capacity` | `SupplierCapacity \| None` | `capacity` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["AgentModelCatalogResponse (backend/app/schemas/agent_routing.py)"]
    n1["AgentModelCatalogFields (backend/app/schemas/agent_routing.py)"]
    n2["get_agent_model_catalog_entry (backend/app/routers/agent_catalog.py)"]
    n3["list_agent_model_catalog (backend/app/routers/agent_catalog.py)"]
    n4["AgentModelCatalogService._catalog_response (backend/app/services/agent_model_catalog_service.py)"]
    n5["AgentModelCatalogService._with_model_capacity (backend/app/services/agent_model_catalog_service.py)"]
    n6["AgentModelCatalogService._with_model_cards (backend/app/services/agent_model_catalog_service.py)"]
    n7["AgentModelCatalogService.get_catalog (backend/app/services/agent_model_catalog_service.py)"]
    n8["AgentModelCatalogService.list_catalog (backend/app/services/agent_model_catalog_service.py)"]
    n9["backend/tests/test_agent_model_catalog_api.py"]
    n10["backend/tests/test_agent_routing_data.py"]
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
    click n0 "../modules/agent_routing.md"
    click n1 "../modules/agent_routing.md"
    click n2 "../modules/agent_catalog.md"
    click n3 "../modules/agent_catalog.md"
    click n4 "../modules/agent_model_catalog_service.md"
    click n5 "../modules/agent_model_catalog_service.md"
    click n6 "../modules/agent_model_catalog_service.md"
    click n7 "../modules/agent_model_catalog_service.md"
    click n8 "../modules/agent_model_catalog_service.md"
    click n9 "../modules/test_agent_model_catalog_api.md"
    click n10 "../modules/test_agent_routing_data.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [agent_routing](../modules/agent_routing.md) | 0 | `capacity`, `created_at`, `id`, `model_cards`, `updated_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `AgentModelCatalogFields` | [agent_routing](../modules/agent_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `get_agent_model_catalog_entry` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `list_agent_model_catalog` | type_reference | [agent_catalog](../modules/agent_catalog.md) | — |
| `AgentModelCatalogService._catalog_response` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `AgentModelCatalogService._with_model_capacity` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `AgentModelCatalogService._with_model_cards` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `AgentModelCatalogService.get_catalog` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `AgentModelCatalogService.list_catalog` | type_reference | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `test_agent_model_catalog_api` | import | [test_agent_model_catalog_api](../modules/test_agent_model_catalog_api.md) | — |
| `test_agent_routing_data` | import | [test_agent_routing_data](../modules/test_agent_routing_data.md) | — |
