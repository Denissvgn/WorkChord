# useTaskDeliveryFacts Module

**Path:** `frontend/src/components/tasks/useTaskDeliveryFacts.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useTaskDeliveryFacts.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskDeliveryEvidence`, `TaskStatus` | Declaration | erased |
| `@tanstack/react-query` | `useQueries` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ListedDelivery`, `UnevidencedRow`, `useListedDelivery` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/gantt/GanttChart.tsx"]
    n1["frontend/src/components/tasks/PipelineView.tsx"]
    n2["frontend/src/components/tasks/TaskAssigneeDisplay.tsx"]
    n3["frontend/src/components/tasks/useTaskAssigneeDisplay.ts"]
    n4["frontend/src/components/tasks/useTaskDeliveryFacts.ts"]
    n5["frontend/src/services/taskService.ts"]
    n6["frontend/src/types/task.ts"]
    n0 --> n2
    n0 --> n4
    n1 --> n2
    n1 --> n4
    n1 --> n6
    n2 --> n3
    n2 --> n4
    n2 --> n6
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n4 --> n5
    n4 --> n6
    n5 --> n6
    click n0 "../modules/GanttChart.md"
    click n1 "../modules/PipelineView.md"
    click n2 "../modules/TaskAssigneeDisplay.md"
    click n3 "../modules/useTaskAssigneeDisplay.md"
    click n4 "../modules/useTaskDeliveryFacts.md"
    click n5 "../modules/taskService.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GanttChart](../modules/GanttChart.md) |
| Inbound | [PipelineView](../modules/PipelineView.md) |
| Inbound | [TaskAssigneeDisplay](../modules/TaskAssigneeDisplay.md) |
| Inbound | [useTaskAssigneeDisplay](../modules/useTaskAssigneeDisplay.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [UnevidencedRow](../entities/UnevidencedRow.md) | Interface | 7 | — | A row of a view whose own read may carry no review evidence: a Gantt row or a pipeline card. |
| [ListedDelivery](../entities/ListedDelivery.md) | Interface | 18 | — | What a surface knows about one row beyond its own read: the iteration list's row for it, and when the surface opened. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useListedDelivery` | `(rows: readonly UnevidencedRow[], { iterationId = null, rowsNameHeld = false }: { iterationId?: number \| null; rowsNameHeld?: boolean } = {})` | — | What the iteration task lists say about the submitted tasks among `rows`, nested ones included. |
