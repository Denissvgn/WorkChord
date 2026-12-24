# useTaskAssigneeDisplay Module

**Path:** `frontend/src/components/tasks/useTaskAssigneeDisplay.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useTaskAssigneeDisplay.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/deliveryState` | `deliveryStateOf` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `./useAgentRowFacts` | `agentRowValues`, `assigneeKind`, `useAgentRowFacts` | — | compiler-dependent |
| `./useTaskDeliveryFacts` | `ListedDelivery` | Declaration | erased |
| `./useTaskRowEdits` | `assigneeOptionsFrom` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useTaskAssigneeDisplay` |
| Constants | `PANEL_READS` |
| Module calls | `PANEL_READS = WeakMap` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskAssigneeDisplay.tsx"]
    n1["frontend/src/components/tasks/TaskReadView.tsx"]
    n2["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n3["frontend/src/components/tasks/useTaskAssigneeDisplay.ts"]
    n4["frontend/src/components/tasks/useTaskDeliveryFacts.ts"]
    n5["frontend/src/components/tasks/useTaskRowEdits.ts"]
    n6["frontend/src/features/deliveryState.ts"]
    n7["frontend/src/services/taskService.ts"]
    n8["frontend/src/services/teamService.ts"]
    n9["frontend/src/types/gantt.ts"]
    n10["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n4
    n0 --> n9
    n0 --> n10
    n1 --> n0
    n1 --> n3
    n1 --> n7
    n1 --> n10
    n2 --> n6
    n2 --> n7
    n2 --> n10
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n7
    n4 --> n10
    n5 --> n7
    n5 --> n8
    n5 --> n10
    n6 --> n10
    n7 --> n10
    n9 --> n10
    click n0 "../modules/TaskAssigneeDisplay.md"
    click n1 "../modules/TaskReadView.md"
    click n2 "../modules/useAgentRowFacts.md"
    click n3 "../modules/useTaskAssigneeDisplay.md"
    click n4 "../modules/useTaskDeliveryFacts.md"
    click n5 "../modules/useTaskRowEdits.md"
    click n6 "../modules/deliveryState.md"
    click n7 "../modules/taskService.md"
    click n8 "../modules/teamService.md"
    click n9 "../modules/types_gantt.md"
    click n10 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskAssigneeDisplay](../modules/TaskAssigneeDisplay.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [useAgentRowFacts](../modules/useAgentRowFacts.md) |
| Outbound | [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md) |
| Outbound | [useTaskRowEdits](../modules/useTaskRowEdits.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useTaskAssigneeDisplay` | `(task: Task \| GanttTask, iterationId: number \| null, followDispatch = false, listed?: ListedDelivery)` | — | The assignee of one task with its status line, Reviewer and delivery state. The row's own read |
