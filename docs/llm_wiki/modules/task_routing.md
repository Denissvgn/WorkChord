# task_routing Module

**Path:** `backend/app/schemas/task_routing.py`

## Description

Structured routing of one task: its first rung, escalation ladder and reviewer.

The routing lives in the task's canonical brief, so brief revisions keep its history and the
brief text renders from it. Every rung and the reviewer name a model catalog entry by key; the
server fills the entry's effort, publisher and alias when it saves the routing.

## Imports

| Source | Symbols |
|--------|---------|
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `field_validator`, `model_validator` |
| `typing` | `Literal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/mcp_agent_tools.py"]
    n1["backend/app/routers/task_domain.py"]
    n2["backend/app/schemas/task.py"]
    n3["backend/app/schemas/task_brief.py"]
    n4["backend/app/schemas/task_routing.py"]
    n5["backend/app/services/agent_work_service.py"]
    n6["backend/app/services/task_brief_service.py"]
    n7["backend/app/services/task_routing_service.py"]
    n8["backend/tests/test_agent_dispatchability.py"]
    n9["backend/tests/test_review_provenance_transports.py"]
    n10["backend/tests/test_strict_delivery_evidence.py"]
    n11["backend/tests/test_supervised_shadow_rework.py"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n6
    n2 --> n3
    n2 --> n4
    n3 --> n4
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n6 --> n3
    n6 --> n4
    n6 --> n7
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n8 --> n4
    n8 --> n7
    n9 --> n3
    n9 --> n4
    n9 --> n6
    n10 --> n3
    n10 --> n4
    n10 --> n6
    n10 --> n9
    n11 --> n3
    n11 --> n4
    n11 --> n5
    n11 --> n6
    n11 --> n9
    click n0 "../modules/mcp_agent_tools.md"
    click n1 "../modules/routers_task_domain.md"
    click n2 "../modules/schemas_task.md"
    click n3 "../modules/schemas_task_brief.md"
    click n4 "../modules/task_routing.md"
    click n5 "../modules/agent_work_service.md"
    click n6 "../modules/task_brief_service.md"
    click n7 "../modules/task_routing_service.md"
    click n8 "../modules/test_agent_dispatchability.md"
    click n9 "../modules/test_review_provenance_transports.md"
    click n10 "../modules/test_strict_delivery_evidence.md"
    click n11 "../modules/test_supervised_shadow_rework.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [mcp_agent_tools](../modules/mcp_agent_tools.md) |
| Inbound | [routers_task_domain](../modules/routers_task_domain.md) |
| Inbound | [schemas_task](../modules/schemas_task.md) |
| Inbound | [schemas_task_brief](../modules/schemas_task_brief.md) |
| Inbound | [agent_work_service](../modules/agent_work_service.md) |
| Inbound | [task_brief_service](../modules/task_brief_service.md) |
| Inbound | [task_routing_service](../modules/task_routing_service.md) |
| Inbound | [test_agent_dispatchability](../modules/test_agent_dispatchability.md) |
| Inbound | [test_review_provenance_transports](../modules/test_review_provenance_transports.md) |
| Inbound | [test_strict_delivery_evidence](../modules/test_strict_delivery_evidence.md) |
| Inbound | [test_supervised_shadow_rework](../modules/test_supervised_shadow_rework.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RoutingConflictMode](../entities/RoutingConflictMode.md) | Type alias | 12 | `Literal['refuse', 'warn']` | — |
| [RoutingResolution](../entities/RoutingResolution.md) | Type alias | 13 | `Literal['check', 'apply_suggestion']` | — |
| [RoutingRung](../entities/task_routing_RoutingRung.md) | Pydantic model | 17 | `BaseModel` | One model catalog entry that may execute the task. |
| [RoutingReviewer](../entities/task_routing_RoutingReviewer.md) | Pydantic model | 36 | `RoutingRung` | The model that reviews the task's result, and optionally the reviewer profile to dispatch. |
| [TaskRouting](../entities/task_routing_TaskRouting.md) | Pydantic model | 43 | `BaseModel` | First rung, escalation ladder and reviewer of one task. |
| [RoutingIssue](../entities/task_routing_RoutingIssue.md) | Pydantic model | 72 | `BaseModel` | One inconsistency between a task's routing, its assignee and the project policy. |
| [RoutingCheck](../entities/task_routing_RoutingCheck.md) | Pydantic model | 83 | `BaseModel` | Routing consistency of one task for one assignee, with a consistent replacement. |
| [RoutingConvert](../entities/RoutingConvert.md) | Pydantic model | 103 | `BaseModel` | Preview or apply the conversion of free-text routing into structure. |
| [RoutingConvertResponse](../entities/RoutingConvertResponse.md) | Pydantic model | 113 | `BaseModel` | Result of a routing conversion preview or apply. |
