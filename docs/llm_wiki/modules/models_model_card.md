# model_card Module

**Path:** `backend/app/models/model_card.py`

## Description

Model cards: what a model is good at, what it costs and how fast it is.

## Imports

| Source | Symbols |
|--------|---------|
| `app.database` | `Base` |
| `app.models.agent` | `AgentModelCatalogEntry` |
| `app.utils.time` | `UTCDateTime`, `utc_now` |
| `datetime` | `date`, `datetime` |
| `decimal` | `Decimal` |
| `sqlalchemy` | `JSON`, `Boolean`, `Numeric`, `text`, `CheckConstraint`, `Date`, `Float`, `ForeignKey`, `Index`, `Integer`, `String`, `Text`, `UniqueConstraint` |
| `sqlalchemy.orm` | `Mapped`, `mapped_column`, `relationship` |
| `typing` | `Any`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/database.py"]
    n1["backend/app/models/__init__.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/model_card.py"]
    n4["backend/app/services/agent_model_catalog_service.py"]
    n5["backend/app/services/model_card_service.py"]
    n6["backend/app/services/model_catalog_cleanup.py"]
    n7["backend/app/services/supplier_run_service.py"]
    n8["backend/app/utils/time.py"]
    n9["backend/tests/test_model_cards.py"]
    n10["backend/tests/test_projectless_agent_writes.py"]
    n11["backend/tests/test_supplier_run_charges.py"]
    n1 --> n2
    n1 --> n3
    n2 --> n0
    n2 --> n8
    n3 --> n0
    n3 --> n2
    n3 --> n8
    n4 --> n2
    n4 --> n3
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n8
    n6 --> n2
    n6 --> n3
    n6 --> n8
    n7 --> n2
    n7 --> n3
    n7 --> n8
    n9 --> n0
    n9 --> n2
    n9 --> n3
    n9 --> n5
    n10 --> n0
    n10 --> n2
    n10 --> n3
    n10 --> n5
    n10 --> n8
    n11 --> n2
    n11 --> n3
    n11 --> n7
    n11 --> n8
    click n0 "../modules/app_database.md"
    click n1 "../modules/models___init__.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_model_card.md"
    click n4 "../modules/agent_model_catalog_service.md"
    click n5 "../modules/model_card_service.md"
    click n6 "../modules/model_catalog_cleanup.md"
    click n7 "../modules/supplier_run_service.md"
    click n8 "../modules/time.md"
    click n9 "../modules/test_model_cards.md"
    click n10 "../modules/test_projectless_agent_writes.md"
    click n11 "../modules/test_supplier_run_charges.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [models___init__](../modules/models___init__.md) |
| Inbound | [agent_model_catalog_service](../modules/agent_model_catalog_service.md) |
| Inbound | [model_card_service](../modules/model_card_service.md) |
| Inbound | [model_catalog_cleanup](../modules/model_catalog_cleanup.md) |
| Inbound | [supplier_run_service](../modules/supplier_run_service.md) |
| Inbound | [test_model_cards](../modules/test_model_cards.md) |
| Inbound | [test_projectless_agent_writes](../modules/test_projectless_agent_writes.md) |
| Inbound | [test_supplier_run_charges](../modules/test_supplier_run_charges.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ModelCard](../entities/models_model_card_ModelCard.md) | 35 | `Base` | One reference card for a model, separate from routing catalog entries. |
| [ModelCardCatalogLink](../entities/ModelCardCatalogLink.md) | 102 | `Base` | Names one routing catalog entry that a model card describes. |
