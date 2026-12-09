# project_access Module

**Path:** `backend/app/schemas/project_access.py`

## Description

Why an agent sees nothing: the notice an agent without a project role is given.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.task_domain` | `RefusalNextStep` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/project_access.py"]
    n1["backend/app/schemas/agent.py"]
    n2["backend/app/schemas/agent_team_setup.py"]
    n3["backend/app/schemas/project_access.py"]
    n4["backend/app/schemas/task_domain.py"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n3 --> n4
    click n0 "../modules/app_project_access.md"
    click n1 "../modules/schemas_agent.md"
    click n2 "../modules/agent_team_setup.md"
    click n3 "../modules/schemas_project_access.md"
    click n4 "../modules/schemas_task_domain.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [app_project_access](../modules/app_project_access.md) |
| Inbound | [schemas_agent](../modules/schemas_agent.md) |
| Inbound | [agent_team_setup](../modules/agent_team_setup.md) |
| Outbound | [schemas_task_domain](../modules/schemas_task_domain.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ProjectAccessNotice](../entities/ProjectAccessNotice.md) | 10 | `BaseModel` | An agent on a managed workspace whose principal holds no project role. |
