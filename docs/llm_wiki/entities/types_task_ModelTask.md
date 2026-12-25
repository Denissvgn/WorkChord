# ModelTask

**Location:** `frontend/src/types/task.ts:618`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `ModelTask` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `title` | `string` | Yes | — | — |
| `project_id` | `number \| null` | Yes | — | — |
| `iteration_id` | `number \| null` | Yes | — | — |
| `version` | `number` | Yes | — | — |
| `assignee_id` | `number \| null` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelTask (frontend/src/types/task.ts)"]
    n1["TaskModelOptions (frontend/src/types/task.ts)"]
    n2["frontend/src/components/team/TaskModelPicker.test.tsx"]
    n3["frontend/src/components/team/TaskModelPicker.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/types_task.md"
    click n2 "../modules/TaskModelPicker.test.md"
    click n3 "../modules/TaskModelPicker.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `assignee_id`, `iteration_id`, `project_id`, `reason`, `task_id`, `title`, `version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `TaskModelOptions` | [types_task](../modules/types_task.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskModelPicker.test` | import | [TaskModelPicker.test](../modules/TaskModelPicker.test.md) | — |
| `TaskModelPicker` | import | [TaskModelPicker](../modules/TaskModelPicker.md) | — |
