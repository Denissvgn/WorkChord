# TaskReviewHistory Module

**Path:** `frontend/src/components/tasks/TaskReviewHistory.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskReviewHistory.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskReviewRecord` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskReviewHistory` |
| Constants | `PAGE_SIZE` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/tasks/TaskEvidenceHistory.test.tsx"]
    n2["frontend/src/components/tasks/TaskReviewHistory.test.tsx"]
    n3["frontend/src/components/tasks/TaskReviewHistory.tsx"]
    n4["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n5["frontend/src/services/taskService.ts"]
    n6["frontend/src/types/task.ts"]
    n7["frontend/src/utils/formatDate.ts"]
    n1 --> n3
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n2 --> n6
    n3 --> n0
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n4 --> n0
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n5 --> n6
    click n0 "../modules/QueryState.md"
    click n1 "../modules/TaskEvidenceHistory.test.md"
    click n2 "../modules/TaskReviewHistory.test.md"
    click n3 "../modules/TaskReviewHistory.md"
    click n4 "../modules/TaskWorkPanel.md"
    click n5 "../modules/taskService.md"
    click n6 "../modules/types_task.md"
    click n7 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskEvidenceHistory.test](../modules/TaskEvidenceHistory.test.md) |
| Inbound | [TaskReviewHistory.test](../modules/TaskReviewHistory.test.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskReviewHistory` | `({ task }: { task: Task })` | — | Every recorded review of the task, newest first. An owner override is labelled, never shown as an independent review. |
