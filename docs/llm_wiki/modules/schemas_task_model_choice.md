# task_model_choice Module

**Path:** `backend/app/schemas/task_model_choice.py`

## Description

Planning choices do not create an execution assignment.

## Imports

| Source | Symbols |
|--------|---------|
| `pydantic` | `BaseModel`, `ConfigDict`, `Field` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_server.py"]
    n1["backend/app/routers/task_domain.py"]
    n2["backend/app/schemas/task_model_choice.py"]
    n3["backend/app/services/task_model_choice.py"]
    n4["backend/tests/test_agent_skill_routing_guidance.py"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n1 --> n3
    n3 --> n2
    n4 --> n0
    n4 --> n2
    click n0 "../modules/mcp_server.md"
    click n1 "../modules/routers_task_domain.md"
    click n2 "../modules/schemas_task_model_choice.md"
    click n3 "../modules/services_task_model_choice.md"
    click n4 "../modules/test_agent_skill_routing_guidance.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_server](../modules/mcp_server.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [services_task_model_choice](../modules/services_task_model_choice.md) |
| Inbound | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ModelTask](../entities/schemas_task_model_choice_ModelTask.md) | 5 | `BaseModel` | — |
| [ModelTaskPage](../entities/schemas_task_model_choice_ModelTaskPage.md) | 15 | `BaseModel` | — |
| [ModelOption](../entities/ModelOption.md) | 20 | `BaseModel` | — |
| [TaskModelOptions](../entities/schemas_task_model_choice_TaskModelOptions.md) | 35 | `ModelTask` | — |
| [SetTaskModel](../entities/SetTaskModel.md) | 46 | `BaseModel` | — |
| [TaskModelSaved](../entities/schemas_task_model_choice_TaskModelSaved.md) | 55 | `BaseModel` | — |
