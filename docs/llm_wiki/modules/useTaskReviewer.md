# useTaskReviewer Module

**Path:** `frontend/src/components/tasks/useTaskReviewer.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useTaskReviewer.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskDetail` | Declaration | erased |
| `./useAgentRowFacts` | `evidenceReviewer` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `reviewerOf`, `useTaskReviewer` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskReviewer.tsx"]
    n1["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n2["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n3["frontend/src/components/tasks/useTaskReviewer.ts"]
    n4["frontend/src/services/taskService.ts"]
    n5["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n5
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n4
    n2 --> n5
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n4 --> n5
    click n0 "../modules/TaskReviewer.md"
    click n1 "../modules/TaskWorkPanel.md"
    click n2 "../modules/useAgentRowFacts.md"
    click n3 "../modules/useTaskReviewer.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskReviewer](../modules/TaskReviewer.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [useAgentRowFacts](../modules/useAgentRowFacts.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useTaskReviewer` | `(task: Task)` | — | The reviewer detail of a submitted task; shared by every part of the page that names who decides |
| `reviewerOf` | `(task: Task, detail: TaskDetail \| undefined)` | — | Who reviews, from the task's own read while its evidence can say, so the panel does not set an |
