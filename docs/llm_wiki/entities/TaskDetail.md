# TaskDetail

**Location:** `frontend/src/types/task.ts:732`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskDetail` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task` | `Task` | Yes | — | — |
| `ancestors` | `TaskReference[]` | Yes | — | — |
| `ancestors_complete` | `boolean` | Yes | — | — |
| `children` | `TaskReferencePage` | Yes | — | — |
| `dependencies` | `TaskReferencePage` | Yes | — | — |
| `execution_context_complete` | `false` | Yes | — | — |
| `reviewer_name` | `string \| null` | No | — | — |
| `postponement` | `TaskPostponementRecord \| null` | No | — | — |
| `approvals` | `TaskApprovals \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskDetail (frontend/src/types/task.ts)"]
    n1["frontend/src/components/gantt/TaskEditDrawer.test.tsx"]
    n2["frontend/src/components/tasks/CurrentTaskDrawer.test.tsx"]
    n3["TaskContextSummary (frontend/src/components/tasks/TaskContextSummary.tsx)"]
    n4["frontend/src/components/tasks/TaskEditorDrawer.flow.test.tsx"]
    n5["frontend/src/components/tasks/TaskEditorDrawer.test.tsx"]
    n6["reviewerOf (frontend/src/components/tasks/useTaskReviewer.ts)"]
    n7["frontend/src/services/taskService.ts"]
    n8["taskDetailResponse (frontend/src/test/fixtures/taskDetail.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskEditDrawer.test.md"
    click n2 "../modules/CurrentTaskDrawer.test.md"
    click n3 "../modules/TaskContextSummary.md"
    click n4 "../modules/TaskEditorDrawer.flow.test.md"
    click n5 "../modules/TaskEditorDrawer.test.md"
    click n6 "../modules/useTaskReviewer.md"
    click n7 "../modules/taskService.md"
    click n8 "../modules/taskDetail.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `ancestors`, `ancestors_complete`, `approvals`, `children`, `dependencies`, `execution_context_complete`, `postponement`, `reviewer_name`, `task` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskEditDrawer.test` | import | [TaskEditDrawer.test](../modules/TaskEditDrawer.test.md) | — |
| `CurrentTaskDrawer.test` | import | [CurrentTaskDrawer.test](../modules/CurrentTaskDrawer.test.md) | — |
| `TaskContextSummary` | type_reference | [TaskContextSummary](../modules/TaskContextSummary.md) | — |
| `TaskEditorDrawer.flow.test` | import | [TaskEditorDrawer.flow.test](../modules/TaskEditorDrawer.flow.test.md) | — |
| `TaskEditorDrawer.test` | import | [TaskEditorDrawer.test](../modules/TaskEditorDrawer.test.md) | — |
| `reviewerOf` | type_reference | [useTaskReviewer](../modules/useTaskReviewer.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
| `taskDetailResponse` | type_reference | [taskDetail](../modules/taskDetail.md) | — |
