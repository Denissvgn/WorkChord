# TaskModelOptions

**Location:** `frontend/src/types/task.ts:648`
**Kind:** Interface
**Bases:** `ModelTask`
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskModelOptions` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `planned_actor_id` | `number \| null` | No | — | — |
| `planned_binding_id` | `number \| null` | No | — | — |
| `planned_catalog_key` | `string \| null` | No | — | — |
| `planned_stale` | `boolean` | No | — | — |
| `options` | `TaskModelOption[]` | Yes | — | — |
| `next_after_binding_id` | `number \| null` | No | — | — |
| `team_id` | `number \| null` | No | — | — |
| `team_source` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskModelOptions (frontend/src/types/task.ts)"]
    n1["ModelTask (frontend/src/types/task.ts)"]
    n2["frontend/src/components/team/TaskModelPicker.tsx"]
    n3["frontend/src/services/taskService.ts"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/types_task.md"
    click n2 "../modules/TaskModelPicker.md"
    click n3 "../modules/taskService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `next_after_binding_id`, `options`, `planned_actor_id`, `planned_binding_id`, `planned_catalog_key`, `planned_stale`, `team_id`, `team_source` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ModelTask` | [types_task](../modules/types_task.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskModelPicker` | import | [TaskModelPicker](../modules/TaskModelPicker.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
