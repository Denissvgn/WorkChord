# TaskApprovalRecord

**Location:** `frontend/src/types/task.ts:746`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

An owner's approval, recorded on the owner's instruction. Advisory: it never accepts work.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `task_id` | `number` | Yes | — | — |
| `approver_name` | `string` | Yes | — | — |
| `approver_principal_id` | `number \| null` | No | — | — |
| `approved_on` | `string` | Yes | — | — |
| `task_version` | `number` | Yes | — | — |
| `brief_revision` | `number` | Yes | — | — |
| `artifact_revision` | `number` | Yes | — | — |
| `note` | `string \| null` | No | — | — |
| `reason` | `string` | Yes | — | — |
| `recorded_by_kind` | `TaskApprovalRecorderKind` | Yes | — | — |
| `recorded_by_principal_id` | `number \| null` | No | — | — |
| `recorded_by_actor_id` | `number \| null` | No | — | — |
| `recorded_by_name` | `string \| null` | No | — | — |
| `created_at` | `string` | Yes | — | — |
| `current` | `boolean` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApprovalRecord (frontend/src/types/task.ts)"]
    n1["isCurrentApproval (frontend/src/components/tasks/ownerApproval.ts)"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n3["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n4["frontend/src/services/taskService.ts"]
    n5["approvalRecord (frontend/src/test/fixtures/ownerApproval.ts)"]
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
| [types_task](../modules/types_task.md) | 0 | `approved_on`, `approver_name`, `approver_principal_id`, `artifact_revision`, `brief_revision`, `created_at`, `current`, `id`, `note`, `reason`, `recorded_by_actor_id`, `recorded_by_kind` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `isCurrentApproval` | type_reference | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) | — |
| `TaskApprovalsPanel.test` | import | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) | — |
| `TaskApprovalsPanel` | import | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
| `approvalRecord` | type_reference | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) | — |
