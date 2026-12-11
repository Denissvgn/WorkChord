# model_catalog_cleanup Module

**Path:** `backend/app/services/model_catalog_cleanup.py`

## Description

Retire redundant declarations while preserving model keys and recorded work.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict`, `lock_planning` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.models.model_card` | `ModelCardCatalogLink` |
| `app.models.supplier_quota` | `IterationModelTarget`, `SupplierModelSetting` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.team` | `ModelCleanupDuplicate`, `ModelCleanupPreview`, `TeamCleanupConfirmation` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES`, `LIVE_RUN_STATE` |
| `app.utils.time` | `utc_now` |
| `collections` | `defaultdict` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `select` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/models/agent.py"]
    n2["backend/app/models/model_card.py"]
    n3["backend/app/models/supplier_quota.py"]
    n4["backend/app/query_limits.py"]
    n5["backend/app/routers/team.py"]
    n6["backend/app/schemas/team.py"]
    n7["backend/app/services/execution_planning_window.py"]
    n8["backend/app/services/model_catalog_cleanup.py"]
    n9["backend/app/utils/time.py"]
    n0 --> n7
    n0 --> n9
    n1 --> n9
    n2 --> n1
    n2 --> n9
    n3 --> n9
    n5 --> n6
    n5 --> n8
    n7 --> n1
    n7 --> n9
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n6
    n8 --> n7
    n8 --> n9
    click n0 "../modules/commands.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/models_model_card.md"
    click n3 "../modules/models_supplier_quota.md"
    click n4 "../modules/query_limits.md"
    click n5 "../modules/routers_team.md"
    click n6 "../modules/schemas_team.md"
    click n7 "../modules/execution_planning_window.md"
    click n8 "../modules/model_catalog_cleanup.md"
    click n9 "../modules/time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_team](../modules/routers_team.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_model_card](../modules/models_model_card.md) |
| Outbound | [models_supplier_quota](../modules/models_supplier_quota.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [schemas_team](../modules/schemas_team.md) |
| Outbound | [execution_planning_window](../modules/execution_planning_window.md) |
| Outbound | [time](../modules/time.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_configuration` | `(entry, cards)` | — | — |
| `model_cleanup` | *(async)* `(db: AsyncSession, confirmation: TeamCleanupConfirmation \| None = None) -> ModelCleanupPreview` | — | — |
