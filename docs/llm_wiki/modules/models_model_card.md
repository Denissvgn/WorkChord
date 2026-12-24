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
    n0["backend"]
    n1["backend/app/models/model_card.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/models_model_card.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (9) |
| Outbound | `backend` (3) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ModelCard](../entities/models_model_card_ModelCard.md) | 35 | `Base` | One reference card for a model, separate from routing catalog entries. |
| [ModelCardCatalogLink](../entities/ModelCardCatalogLink.md) | 102 | `Base` | Names one routing catalog entry that a model card describes. |
