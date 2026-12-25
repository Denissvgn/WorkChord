# TaskModelOption

**Location:** `frontend/src/types/task.ts:633`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskModelOption` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `actor_id` | `number` | Yes | — | — |
| `actor_name` | `string` | Yes | — | — |
| `binding_id` | `number` | Yes | — | — |
| `binding_revision` | `number` | Yes | — | — |
| `catalog_key` | `string` | Yes | — | — |
| `model` | `string` | Yes | — | — |
| `assignee_id` | `number` | Yes | — | — |
| `effort` | `string` | Yes | — | — |
| `quota_mode` | `string \| null` | Yes | — | — |
| `available_hours` | `number \| null` | Yes | — | — |
| `reason` | `string \| null` | Yes | — | — |
| `revision` | `string` | Yes | — | — |
| `observation` | `import('./supplierQuota').QuotaObservation \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskModelOption (frontend/src/types/task.ts)"]
    n1["frontend/src/components/team/TaskModelPicker.test.tsx"]
    n2["frontend/src/components/team/TaskModelPicker.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskModelPicker.test.md"
    click n2 "../modules/TaskModelPicker.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `actor_id`, `actor_name`, `assignee_id`, `available_hours`, `binding_id`, `binding_revision`, `catalog_key`, `effort`, `model`, `observation`, `quota_mode`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskModelPicker.test` | import | [TaskModelPicker.test](../modules/TaskModelPicker.test.md) | — |
| `TaskModelPicker` | import | [TaskModelPicker](../modules/TaskModelPicker.md) | — |
