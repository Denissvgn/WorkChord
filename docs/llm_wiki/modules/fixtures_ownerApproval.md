# ownerApproval Module

**Path:** `frontend/src/test/fixtures/ownerApproval.ts`

## Description

_Auto-generated from `frontend/src/test/fixtures/ownerApproval.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/tasks/taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `../../types/task` | `OwnerApprovalGate`, `OwnerApprovalWait`, `Task`, `TaskApprovalRecord`, `TaskApprovals` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `approvalRecord`, `approvalTask`, `approvalWait`, `approvalsRead`, `earlierRecord`, `gateTask`, `gateWait`, `noRecord`, `oneRecord`, `recordActions`, `waitsForGate` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanBlockersSection.test.tsx"]
    n1["frontend/src/components/tasks/OwnerApprovalNotice.test.tsx"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n3["frontend/src/components/tasks/taskEditorContract.ts"]
    n4["frontend/src/components/tasks/TaskEditorDrawer.test.tsx"]
    n5["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n6["frontend/src/test/fixtures/ownerApproval.ts"]
    n7["frontend/src/types/task.ts"]
    n0 --> n6
    n0 --> n7
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n2 --> n7
    n3 --> n7
    n4 --> n6
    n4 --> n7
    n5 --> n6
    n6 --> n3
    n6 --> n7
    click n0 "../modules/PlanBlockersSection.test.md"
    click n1 "../modules/OwnerApprovalNotice.test.md"
    click n2 "../modules/TaskApprovalsPanel.test.md"
    click n3 "../modules/taskEditorContract.md"
    click n4 "../modules/TaskEditorDrawer.test.md"
    click n5 "../modules/WaitingWorkNotice.test.md"
    click n6 "../modules/fixtures_ownerApproval.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanBlockersSection.test](../modules/PlanBlockersSection.test.md) |
| Inbound | [OwnerApprovalNotice.test](../modules/OwnerApprovalNotice.test.md) |
| Inbound | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) |
| Inbound | [TaskEditorDrawer.test](../modules/TaskEditorDrawer.test.md) |
| Inbound | [WaitingWorkNotice.test](../modules/WaitingWorkNotice.test.md) |
| Outbound | [taskEditorContract](../modules/taskEditorContract.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `approvalTask` | `(overrides: Partial<Task> = {}) -> Task` | — | A gate, "Design export" (#9), and the planned work that depends on it, "Build export" (#12). |
| `gateTask` | `(overrides: Partial<Task> = {}) -> Task` | — | — |
| `gateWait` | `(overrides: Partial<OwnerApprovalGate> = {}) -> OwnerApprovalGate` | — | — |
| `approvalWait` | `(gates: OwnerApprovalGate[] = [gateWait()], total = gates.length) -> OwnerApprovalWait` | — | — |
| `approvalRecord` | `(overrides: Partial<TaskApprovalRecord> = {}) -> TaskApprovalRecord` | — | — |
| `approvalsRead` | `(overrides: Partial<TaskApprovals> = {}) -> TaskApprovals` | — | — |
| `noRecord` | `()` | — | The gate's approvals: none, one current, one of an earlier revision; and what the dependent reads. |
| `oneRecord` | `()` | — | — |
| `earlierRecord` | `()` | — | — |
| `waitsForGate` | `(waiting_on = [{ task_id: 9, title: 'Design export' as string \| null }])` | — | — |
| `recordActions` | `(allowed: boolean, taskId = 9, version = 3)` | — | — |
