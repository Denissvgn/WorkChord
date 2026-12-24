# TaskReviewer Module

**Path:** `frontend/src/components/tasks/TaskReviewer.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskReviewer.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `Task` | Declaration | erased |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `./useTaskReviewer` | `reviewerOf`, `useTaskReviewer` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskReviewer` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/tasks/deliveryCases.test.tsx"]
    n2["frontend/src/components/tasks/deliveryLabels.test.tsx"]
    n3["frontend/src/components/tasks/deliveryReads.test.tsx"]
    n4["frontend/src/components/tasks/TaskReviewer.tsx"]
    n5["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n6["frontend/src/components/tasks/useTaskReviewer.ts"]
    n7["frontend/src/types/task.ts"]
    n1 --> n4
    n1 --> n7
    n2 --> n4
    n2 --> n7
    n3 --> n4
    n3 --> n7
    n4 --> n0
    n4 --> n6
    n4 --> n7
    n5 --> n0
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n6 --> n7
    click n0 "../modules/QueryState.md"
    click n1 "../modules/deliveryCases.test.md"
    click n2 "../modules/deliveryLabels.test.md"
    click n3 "../modules/deliveryReads.test.md"
    click n4 "../modules/TaskReviewer.md"
    click n5 "../modules/TaskWorkPanel.md"
    click n6 "../modules/useTaskReviewer.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [deliveryCases.test](../modules/deliveryCases.test.md) |
| Inbound | [deliveryLabels.test](../modules/deliveryLabels.test.md) |
| Inbound | [deliveryReads.test](../modules/deliveryReads.test.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [useTaskReviewer](../modules/useTaskReviewer.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskReviewer` | `({ task }: { task: Task })` | — | Who reviews submitted work: the agent with the live review assignment, or any authorized person. |
