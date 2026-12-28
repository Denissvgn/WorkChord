# TaskApprovals

**Location:** `frontend/src/types/task.ts:754`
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
    n1["frontend/src/components/tasks/ownerApproval.ts"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n3["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n4["frontend/src/services/taskService.ts"]
    n5["approvalsRead (frontend/src/test/fixtures/ownerApproval.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/tasks_ownerApproval.md"
    click n2 "../modules/TaskApprovalsPanel.test.md"
    click n3 "../modules/TaskApprovalsPanel.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/fixtures_ownerApproval.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `advisory`, `approval_gate`, `approvals`, `task_id`, `waiting_on` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ownerApproval` | import | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) | — |
| `TaskApprovalsPanel.test` | import | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) | — |
| `TaskApprovalsPanel` | import | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
| `approvalsRead` | type_reference | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) | — |
