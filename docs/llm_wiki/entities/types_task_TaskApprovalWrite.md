# TaskApprovalWrite

**Location:** `frontend/src/types/task.ts:639`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskApprovalWrite` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `approver_name` | `string` | No | — | — |
| `approver_principal_id` | `number` | No | — | — |
| `approved_on` | `string` | No | — | — |
| `brief_revision` | `number` | Yes | — | — |
| `artifact_revision` | `number` | Yes | — | — |
| `note` | `string` | No | — | — |
| `reason` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalWrite (frontend/src/types/task.ts)"]
    n1["frontend/src/services/taskService.ts"]
    n1 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/taskService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `approved_on`, `approver_name`, `approver_principal_id`, `artifact_revision`, `brief_revision`, `note`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `taskService` | import | [taskService](../modules/taskService.md) | — |
