# task_domain Module

**Path:** `backend/app/schemas/task_domain.py`

## Description

Explicit task commands and typed action availability.

## Imports

| Source | Symbols |
|--------|---------|
| `pydantic` | `BaseModel`, `ConfigDict`, `Field`, `model_validator` |
| `typing` | `Any`, `Literal`, `Optional` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/schemas/task_domain.py"]
    n2["scripts"]
    n0 --> n1
    n2 --> n1
    click n1 "../modules/schemas_task_domain.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (22) |
| Inbound | `scripts` (1) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 23 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskAction](../entities/TaskAction.md) | Type alias | 7 | `Literal['start_manual', 'resolve_manual', 'block', 'unblock', 'cancel', 'reopen', 'commit', 'uncommit', 'hold_for_merge']` | — |
| [TaskActionRequest](../entities/TaskActionRequest.md) | Pydantic model | 10 | `BaseModel` | — |
| [RefusalNextStep](../entities/schemas_task_domain_RefusalNextStep.md) | Pydantic model | 30 | `BaseModel` | What a person or agent may do about a refusal, from the shared refusal catalogue. |
| [CodedRefusal](../entities/CodedRefusal.md) | Pydantic model | 40 | `BaseModel` | A review or acceptance refused for one specific cause, with the catalogue's next step when it has one. |
| [CodedRefusalResponse](../entities/CodedRefusalResponse.md) | Pydantic model | 48 | `BaseModel` | The error body of a coded refusal. |
| [RootBlocker](../entities/schemas_task_domain_RootBlocker.md) | Pydantic model | 54 | `BaseModel` | The first task in a dependency chain that is blocked for its own reason. |
| [TaskActionBlocker](../entities/TaskActionBlocker.md) | Pydantic model | 64 | `BaseModel` | — |
| [TaskActionAvailability](../entities/schemas_task_domain_TaskActionAvailability.md) | Pydantic model | 71 | `BaseModel` | — |
| [TaskActionsResponse](../entities/TaskActionsResponse.md) | Pydantic model | 82 | `BaseModel` | — |
| [BacklogRestoreRequest](../entities/BacklogRestoreRequest.md) | Pydantic model | 91 | `BaseModel` | — |
