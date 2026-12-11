# team_cleanup Module

**Path:** `backend/app/services/team_cleanup.py`

## Description

Observe and remove non-person directory members in one operator transaction.

## Imports

| Source | Symbols |
|--------|---------|
| `app.commands` | `PlanningConflict`, `lock_planning` |
| `app.models.iteration` | `Iteration` |
| `app.models.team_member` | `TeamMember` |
| `app.schemas.agent` | `AgentActorUpdate` |
| `app.schemas.team` | `TeamCleanupPreview` |
| `app.services.agent_work_service` | `AgentWorkService` |
| `app.services.team_service` | `TeamService` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/commands.py"]
    n1["backend/app/models/iteration.py"]
    n2["backend/app/models/team_member.py"]
    n3["backend/app/routers/team.py"]
    n4["backend/app/schemas/agent.py"]
    n5["backend/app/schemas/team.py"]
    n6["backend/app/services/agent_work_service.py"]
    n7["backend/app/services/team_cleanup.py"]
    n8["backend/app/services/team_service.py"]
    n0 --> n1
    n1 --> n2
    n2 --> n1
    n3 --> n5
    n3 --> n7
    n3 --> n8
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n4
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n8 --> n0
    n8 --> n1
    n8 --> n2
    n8 --> n5
    click n0 "../modules/commands.md"
    click n1 "../modules/models_iteration.md"
    click n2 "../modules/team_member.md"
    click n3 "../modules/routers_team.md"
    click n4 "../modules/schemas_agent.md"
    click n5 "../modules/schemas_team.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/team_cleanup.md"
    click n8 "../modules/team_service.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [routers_team](../modules/routers_team.md) |
| Outbound | [commands](../modules/commands.md) |
| Outbound | [models_iteration](../modules/models_iteration.md) |
| Outbound | [team_member](../modules/team_member.md) |
| Outbound | [schemas_agent](../modules/schemas_agent.md) |
| Outbound | [schemas_team](../modules/schemas_team.md) |
| Outbound | [agent_work_service](../modules/agent_work_service.md) |
| Outbound | [team_service](../modules/team_service.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `observe_team_cleanup` | *(async)* `(db, operator)` | — | — |
| `apply_team_cleanup` | *(async)* `(db, operator, confirmation)` | — | — |
