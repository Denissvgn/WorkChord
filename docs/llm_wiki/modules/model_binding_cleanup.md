# model_binding_cleanup Module

**Path:** `backend/app/services/model_binding_cleanup.py`

## Description

Archive catalog bindings owned by disabled agents under operator confirmation.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict`, `lock_planning` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentModelCatalogEntry`, `AgentRun`, `AgentTaskAssignment`, `TaskEvent` |
| `app.query_limits` | `CollectionLimitExceededError`, `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.team` | `BindingCleanupAgent`, `BindingCleanupPreview`, `TeamCleanupConfirmation` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES`, `LIVE_RUN_STATE` |
| `app.utils.time` | `utc_now` |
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
    n2["backend/app/query_limits.py"]
    n3["backend/app/routers/team.py"]
    n4["backend/app/schemas/team.py"]
    n5["backend/app/services/execution_planning_window.py"]
    n6["backend/app/services/model_binding_cleanup.py"]
    n7["backend/app/utils/time.py"]
    n0 --> n5
    n0 --> n7
    n1 --> n7
    n3 --> n4
    n3 --> n6
    n5 --> n1
    n5 --> n7
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n4
    n6 --> n5
    n6 --> n7
    click n0 "../modules/commands.md"
    click n1 "../modules/models_agent.md"
    click n2 "../modules/query_limits.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/schemas_team.md"
    click n5 "../modules/execution_planning_window.md"
    click n6 "../modules/model_binding_cleanup.md"
    click n7 "../modules/time.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_team](../modules/routers_team.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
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
| `binding_cleanup` | *(async)* `(db: AsyncSession, confirmation: TeamCleanupConfirmation \| None = None) -> BindingCleanupPreview` | — | — |
