# ModelCardCatalogLink

**Location:** `backend/app/models/model_card.py:96`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_model_card](../modules/models_model_card.md)

## Description

Names one routing catalog entry that a model card describes.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `card_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('model_cards.id', ondelete='CASCADE'), nullable=False)` | — |
| `catalog_entry_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('agent_model_catalog_entries.id', ondelete='RESTRICT'), nullable=False)` | — |
| `active` | `Mapped[bool]` | `mapped_column(Boolean, default=True, server_default=text('true'), nullable=False)` | — |
| `card` | `Mapped[ModelCard]` | `relationship(ModelCard, back_populates='catalog_links')` | — |
| `catalog_entry` | `Mapped[AgentModelCatalogEntry]` | `relationship(AgentModelCatalogEntry)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardCatalogLink (backend/app/models/model_card.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_model_catalog_service.py"]
    n4["ModelCardService._apply_links (backend/app/services/model_card_service.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/models_model_card.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_model_catalog_service.md"
    click n4 "../modules/model_card_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_model_card](../modules/models_model_card.md) | 0 | `active`, `card`, `card_id`, `catalog_entry`, `catalog_entry_id`, `id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_model_catalog_service` | import | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) | — |
| `ModelCardService._apply_links` | call | [model_card_service](../modules/model_card_service.md) | 1 |
