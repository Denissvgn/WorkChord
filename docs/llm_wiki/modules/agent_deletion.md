# agent_deletion Module

**Path:** `backend/app/services/agent_deletion.py`

## Description

Review a disabled agent for permanent deletion or history-preserving directory archival.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict`, `lock_planning` |
| `app.database` | `Base` |
| `app.models.agent` | `AgentActor`, `AgentModelBinding`, `AgentRun`, `AgentTaskAssignment`, `AgentTeamManagedObject`, `AgentTeamTopology`, `AgentTeamTopologyMember`, `TaskEvent` |
| `app.models.identity` | `Principal`, `PrincipalProfileLink`, `ProjectMembership` |
| `app.models.task` | `Task` |
| `app.query_limits` | `MAX_BOUNDED_LIST_ITEMS` |
| `app.schemas.team` | `AgentDeletionPreview`, `TeamCleanupConfirmation` |
| `app.services.execution_planning_window` | `LIVE_ASSIGNMENT_STATES`, `LIVE_RUN_STATE` |
| `fastapi` | `HTTPException` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `delete`, `func`, `literal`, `or_`, `select`, `union_all` |
| `sqlalchemy.ext.asyncio` | `AsyncSession` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/database.py"]
    n2["backend/app/models/agent.py"]
    n3["backend/app/models/identity.py"]
    n4["backend/app/models/task.py"]
    n5["backend/app/query_limits.py"]
    n6["backend/app/routers/team.py"]
    n7["backend/app/schemas/team.py"]
    n8["backend/app/services/agent_deletion.py"]
    n9["backend/app/services/execution_planning_window.py"]
    n0 --> n4
    n0 --> n9
    n1 --> n0
    n2 --> n1
    n2 --> n4
    n3 --> n1
    n4 --> n1
    n4 --> n2
    n6 --> n1
    n6 --> n7
    n6 --> n8
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n3
    n8 --> n4
    n8 --> n5
    n8 --> n7
    n8 --> n9
    n9 --> n2
    n9 --> n3
    click n0 "../modules/commands.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models_agent.md"
    click n3 "../modules/models_identity.md"
    click n4 "../modules/models_task.md"
    click n5 "../modules/query_limits.md"
    click n6 "../modules/routers_team.md"
    click n7 "../modules/schemas_team.md"
    click n8 "../modules/agent_deletion.md"
    click n9 "../modules/execution_planning_window.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_team](../modules/routers_team.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [app_database](../modules/app_database.md) |
| Outbound | [models_agent](../modules/models_agent.md) |
| Outbound | [models_identity](../modules/models_identity.md) |
| Outbound | [models_task](../modules/models_task.md) |
| Outbound | [query_limits](../modules/query_limits.md) |
| Outbound | [schemas_team](../modules/schemas_team.md) |
| Outbound | [execution_planning_window](../modules/execution_planning_window.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_owned_rows` | *(async)* `(db, model, condition, applying)` | — | — |
| `_retained_references` | *(async)* `(db, targets, handled)` | — | — |
| `_is_setup_receipt` | `(event, actor_id)` | — | — |
| `_count` | `(model, condition)` | — | — |
| `_protection` | *(async)* `(db, actor, principal_ids)` | — | — |
| `agent_deletion` | *(async)* `(db: AsyncSession, actor_id: int, confirmation: TeamCleanupConfirmation \| None = None, *, operation = 'delete') -> AgentDeletionPreview` | — | — |
