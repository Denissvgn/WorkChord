# deliveryReads.test Module

**Path:** `frontend/src/components/tasks/deliveryReads.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/deliveryReads.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../../test/fixtures/taskDetail` | `taskDetailResponse` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task`, `TaskDeliveryEvidence` | Declaration | erased |
| `../gantt/GanttChart` | `GanttChart` | — | compiler-dependent |
| `./PipelineView` | `PipelineView` | — | compiler-dependent |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./TaskReviewer` | `TaskReviewer` | — | compiler-dependent |
| `./usePipelineBoard` | `usePipelineBoard` | Declaration | erased |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `tasksApi`, `base`, `claim` |
| Module calls | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/gantt/GanttChart.tsx"]
    n1["frontend/src/components/tasks/deliveryReads.test.tsx"]
    n2["frontend/src/components/tasks/PipelineView.tsx"]
    n3["frontend/src/components/tasks/TaskReadView.tsx"]
    n4["frontend/src/components/tasks/TaskReviewer.tsx"]
    n5["frontend/src/components/tasks/usePipelineBoard.ts"]
    n6["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n7["frontend/src/test/fixtures/taskDetail.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/gantt.ts"]
    n10["frontend/src/types/task.ts"]
    n0 --> n9
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n2 --> n5
    n2 --> n10
    n3 --> n10
    n4 --> n10
    n6 --> n10
    n7 --> n10
    n9 --> n10
    click n0 "../modules/GanttChart.md"
    click n1 "../modules/deliveryReads.test.md"
    click n2 "../modules/PipelineView.md"
    click n3 "../modules/TaskReadView.md"
    click n4 "../modules/TaskReviewer.md"
    click n5 "../modules/usePipelineBoard.md"
    click n6 "../modules/deliveryEvidence.md"
    click n7 "../modules/taskDetail.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_gantt.md"
    click n10 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [GanttChart](../modules/GanttChart.md) |
| Outbound | [PipelineView](../modules/PipelineView.md) |
| Outbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [TaskReviewer](../modules/TaskReviewer.md) |
| Outbound | [usePipelineBoard](../modules/usePipelineBoard.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [taskDetail](../modules/taskDetail.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
