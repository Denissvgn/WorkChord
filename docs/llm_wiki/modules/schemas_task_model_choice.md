# task_model_choice Module

**Path:** `backend/app/schemas/task_model_choice.py`

## Description

Planning choices do not create an execution assignment.

## Imports

| Source | Symbols |
|--------|---------|
| `app.schemas.supplier_quota` | `QuotaObservation` |
| `pydantic` | `BaseModel`, `ConfigDict`, `Field` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_server.py"]
    n1["backend/app/routers/task_domain.py"]
    n2["backend/app/schemas/supplier_quota.py"]
    n3["backend/app/schemas/task_model_choice.py"]
    n4["backend/app/services/task_model_choice.py"]
    n5["backend/tests/test_agent_skill_routing_guidance.py"]
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n1 --> n4
    n3 --> n2
    n4 --> n3
    n5 --> n0
    n5 --> n3
    click n0 "../modules/mcp_server.md"
    click n1 "../modules/routers_task_domain.md"
    click n2 "../modules/schemas_supplier_quota.md"
    click n3 "../modules/schemas_task_model_choice.md"
    click n4 "../modules/services_task_model_choice.md"
    click n5 "../modules/test_agent_skill_routing_guidance.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_server](../modules/mcp_server.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [services_task_model_choice](../modules/services_task_model_choice.md) |
| Inbound | [test_agent_skill_routing_guidance](../modules/test_agent_skill_routing_guidance.md) |
| Outbound | [schemas_supplier_quota](../modules/schemas_supplier_quota.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [ModelTask](../entities/schemas_task_model_choice_ModelTask.md) | 7 | `BaseModel` | — |
| [ModelTaskPage](../entities/schemas_task_model_choice_ModelTaskPage.md) | 17 | `BaseModel` | — |
| [ModelOption](../entities/ModelOption.md) | 22 | `BaseModel` | — |
| [TaskModelOptions](../entities/schemas_task_model_choice_TaskModelOptions.md) | 38 | `ModelTask` | — |
| [SetTaskModel](../entities/SetTaskModel.md) | 49 | `BaseModel` | — |
| [TaskModelSaved](../entities/schemas_task_model_choice_TaskModelSaved.md) | 58 | `BaseModel` | — |
