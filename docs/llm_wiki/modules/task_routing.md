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
    n0["backend"]
    n1["backend/app/schemas/task_routing.py"]
    n0 --> n1
    click n1 "../modules/task_routing.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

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
| [RoutingCheckRequest](../entities/RoutingCheckRequest.md) | Pydantic model | 103 | `BaseModel` | A routing and an assignee to check together, without saving either. |
| [RoutingConvert](../entities/RoutingConvert.md) | Pydantic model | 112 | `BaseModel` | Preview or apply the conversion of free-text routing into structure. |
| [RoutingConvertResponse](../entities/RoutingConvertResponse.md) | Pydantic model | 122 | `BaseModel` | Result of a routing conversion preview or apply. |
