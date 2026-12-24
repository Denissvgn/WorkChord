# ModelCardCatalogLink

**Location:** `backend/app/models/model_card.py:102`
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
    n5["backend/app/services/model_catalog_cleanup.py"]
    n6["backend/app/services/supplier_run_service.py"]
    n7["backend/tests/test_model_cards.py"]
    n8["backend/tests/test_model_command_audit.py"]
    n9["store (backend/tests/test_projectless_agent_writes.py)"]
    n10["test_card_estimates_read_the_linked_model_card_row (backend/tests/test_supplier_run_charges.py)"]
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
    click n0 "../modules/models_model_card.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_model_catalog_service.md"
    click n4 "../modules/model_card_service.md"
    click n5 "../modules/model_catalog_cleanup.md"
    click n6 "../modules/supplier_run_service.md"
    click n7 "../modules/test_model_cards.md"
    click n8 "../modules/test_model_command_audit.md"
    click n9 "../modules/test_projectless_agent_writes.md"
    click n10 "../modules/test_supplier_run_charges.md"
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
| `model_catalog_cleanup` | import | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) | — |
| `supplier_run_service` | import | [supplier_run_service](../modules/supplier_run_service.md) | — |
| `test_model_cards` | import | [test_model_cards](../modules/test_model_cards.md) | — |
| `test_model_command_audit` | import | [test_model_command_audit](../modules/test_model_command_audit.md) | — |
| `store` | call | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) | 1 |
| `test_card_estimates_read_the_linked_model_card_row` | call | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) | 2 |
