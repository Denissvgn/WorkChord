# claimExpiry.test Module

**Path:** `frontend/src/components/tasks/claimExpiry.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/claimExpiry.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../gantt/GanttChart` | `GanttChart` | — | compiler-dependent |
| `../projects/ProjectTaskTree` | `ProjectTaskTree` | — | compiler-dependent |
| `./KanbanBoard/KanbanBoard` | `KanbanBoard` | — | compiler-dependent |
| `./PipelineView` | `PipelineView` | — | compiler-dependent |
| `./TaskList` | `TaskList` | — | compiler-dependent |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./usePipelineBoard` | `usePipelineBoard` | Declaration | erased |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `@testing-library/react` | `act`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `tasksApi`, `start`, `claimed`, `retained`, `SURFACES` |
| Module calls | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `start = parse`, `beforeEach`, `afterEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/gantt/GanttChart.tsx"]
    n1["frontend/src/components/projects/ProjectTaskTree.tsx"]
    n2["frontend/src/components/tasks/claimExpiry.test.tsx"]
    n3["frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx"]
    n4["frontend/src/components/tasks/PipelineView.tsx"]
    n5["frontend/src/components/tasks/TaskList.tsx"]
    n6["frontend/src/components/tasks/TaskReadView.tsx"]
    n7["frontend/src/components/tasks/usePipelineBoard.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/gantt.ts"]
    n10["frontend/src/types/task.ts"]
    n0 --> n9
    n1 --> n10
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n3 --> n10
    n4 --> n7
    n4 --> n10
    n5 --> n10
    n6 --> n10
    n9 --> n10
    click n0 "../modules/GanttChart.md"
    click n1 "../modules/ProjectTaskTree.md"
    click n2 "../modules/claimExpiry.test.md"
    click n3 "../modules/KanbanBoard.md"
    click n4 "../modules/PipelineView.md"
    click n5 "../modules/TaskList.md"
    click n6 "../modules/TaskReadView.md"
    click n7 "../modules/usePipelineBoard.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_gantt.md"
    click n10 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [GanttChart](../modules/GanttChart.md) |
| Outbound | [ProjectTaskTree](../modules/ProjectTaskTree.md) |
| Outbound | [KanbanBoard](../modules/KanbanBoard.md) |
| Outbound | [PipelineView](../modules/PipelineView.md) |
| Outbound | [TaskList](../modules/TaskList.md) |
| Outbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [usePipelineBoard](../modules/usePipelineBoard.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
