# TaskApprovals

**Location:** `frontend/src/types/task.ts:630`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskApprovals` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `approval_gate` | `boolean` | Yes | — | — |
| `approvals` | `TaskApprovalRecord[]` | Yes | — | — |
| `waiting_on` | `{ task_id: number; title?: string \| null }[]` | Yes | — | — |
| `advisory` | `true` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovals (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n2["frontend/src/services/taskService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskApprovalsPanel.test.md"
    click n2 "../modules/taskService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `advisory`, `approval_gate`, `approvals`, `task_id`, `waiting_on` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskApprovalsPanel.test` | import | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
