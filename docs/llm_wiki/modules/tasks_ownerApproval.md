# ownerApproval Module

**Path:** `frontend/src/components/tasks/ownerApproval.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/ownerApproval.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskApprovalRecord`, `TaskApprovals` | Declaration | erased |
| `@tanstack/react-query` | `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OwnerApproval`, `WaitingGate`, `approvalsHeadingId`, `approvalsKey`, `awaitsItsStart`, `isCurrentApproval`, `useOwnerApproval` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/ownerApproval.ts"]
    n1["frontend/src/components/tasks/OwnerApprovalNotice.test.tsx"]
    n2["frontend/src/components/tasks/OwnerApprovalNotice.tsx"]
    n3["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n4["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n5["frontend/src/components/tasks/TaskOwnWork.test.tsx"]
    n6["frontend/src/components/tasks/TaskReadView.tsx"]
    n7["frontend/src/services/taskService.ts"]
    n8["frontend/src/types/task.ts"]
    n0 --> n7
    n0 --> n8
    n1 --> n0
    n1 --> n6
    n1 --> n8
    n2 --> n0
    n2 --> n7
    n2 --> n8
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n8
    n4 --> n0
    n4 --> n7
    n4 --> n8
    n5 --> n0
    n5 --> n2
    n5 --> n8
    n6 --> n0
    n6 --> n2
    n6 --> n7
    n6 --> n8
    n7 --> n8
    click n0 "../modules/tasks_ownerApproval.md"
    click n1 "../modules/OwnerApprovalNotice.test.md"
    click n2 "../modules/OwnerApprovalNotice.md"
    click n3 "../modules/TaskApprovalsPanel.test.md"
    click n4 "../modules/TaskApprovalsPanel.md"
    click n5 "../modules/TaskOwnWork.test.md"
    click n6 "../modules/TaskReadView.md"
    click n7 "../modules/taskService.md"
    click n8 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OwnerApprovalNotice.test](../modules/OwnerApprovalNotice.test.md) |
| Inbound | [OwnerApprovalNotice](../modules/OwnerApprovalNotice.md) |
| Inbound | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) |
| Inbound | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) |
| Inbound | [TaskOwnWork.test](../modules/TaskOwnWork.test.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [WaitingGate](../entities/WaitingGate.md) | Interface | 22 | — | — |
| [OwnerApproval](../entities/OwnerApproval.md) | Interface | 30 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `approvalsKey` | `(taskId: number)` | — | Under the live actions root, so recording an approval refreshes this task's and its dependants' availability. |
| `approvalsHeadingId` | `(taskId: number)` | — | The heading of the task's Owner approvals section, where the notice at the top of the task sends a recorder. |
| `isCurrentApproval` | `(record: TaskApprovalRecord, task: Task)` | — | Whether a record speaks for the task as it was opened. The server's flag holds for the moment it was read, so a |
| `awaitsItsStart` | `(task: Task)` | — | Whether a missing approval still holds the start of this task: planned, not canceled, without subtasks. |
| `useOwnerApproval` | `(task: Task) -> OwnerApproval` | — | The one decision of what the task view says about owner approvals. An approvals answer received since the task was |
