# model_card_service Module

**Path:** `backend/app/services/model_card_service.py`

## Description

Model cards: reads for planning readers, audited writes for catalog authors.

A card is reference material for choosing a model. It is stored apart from the
routing catalog, names the catalog entries it describes by key, and never feeds
a routing decision.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.authority` | `CATALOG_WRITE_SCOPE`, `attributed_command` |
| `app.commands` | `command_transaction` |
| `app.models.agent` | `AgentActor`, `AgentModelCatalogEntry`, `TaskEvent` |
| `app.models.model_card` | `ModelCard`, `ModelCardCatalogLink` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.agent_planning` | `AgentPlanningCommandContext` |
| `app.schemas.agent_routing` | `AgentModelMutationReceipt` |
| `app.schemas.model_card` | `ModelCardCreate`, `ModelCardFieldError`, `ModelCardImportItem`, `ModelCardImportReport`, `ModelCardImportRefusal`, `ModelCardImportRequest`, `ModelCardResponse`, `ModelCardRetire`, `ModelCardUpdate` |
| `app.services.agent_model_catalog_service` | `AgentModelCatalogService`, `AgentModelConflictError`, `_MutationResult` |
| `app.services.agent_service` | `AgentPermissionError`, `actor_has_scope` |
| `app.utils.time` | `utc_now` |
| `decimal` | `Decimal` |
| `json` | `json` |
| `pydantic` | `ValidationError` |
| `sqlalchemy` | `select`, `update` |
| `sqlalchemy.exc` | `IntegrityError` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |
| `sqlalchemy.orm` | `selectinload` |
| `typing` | `Any` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/model_card_service.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/model_card_service.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (6) |
| Outbound | `backend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

> All 17 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ModelCardRefusedError](../entities/ModelCardRefusedError.md) | 70 | `Exception` | A request whose body is well formed but names something that does not exist. |
| [ModelCardService](../entities/ModelCardService.md) | 86 | — | Read cards and run the audited card commands. |
