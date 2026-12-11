# assigneeDisplay.test Module

**Path:** `frontend/src/components/tasks/assigneeDisplay.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/assigneeDisplay.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentPipelineColumn` | Declaration | erased |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../gantt/GanttChart` | `GanttChart` | — | compiler-dependent |
| `./KanbanBoard/KanbanCard` | `KanbanCard` | — | compiler-dependent |
| `./PipelineView` | `PipelineView` | — | compiler-dependent |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./TaskRow` | `TaskRow` | — | compiler-dependent |
| `./useAgentRowFacts` | `agentRowValues`, `useAgentRowFacts` | — | compiler-dependent |
| `./usePipelineBoard` | `usePipelineBoard` | Declaration | erased |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `services`, `base`, `options`, `listOptions` |
| Module calls | `services = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/gantt/GanttChart.tsx"]
    n1["frontend/src/components/tasks/assigneeDisplay.test.tsx"]
    n2["frontend/src/components/tasks/KanbanBoard/KanbanCard.tsx"]
    n3["frontend/src/components/tasks/PipelineView.tsx"]
    n4["frontend/src/components/tasks/TaskReadView.tsx"]
    n5["frontend/src/components/tasks/TaskRow.tsx"]
    n6["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n7["frontend/src/components/tasks/usePipelineBoard.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/agent.ts"]
    n10["frontend/src/types/gantt.ts"]
    n11["frontend/src/types/task.ts"]
    n0 --> n10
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
    n1 --> n11
    n2 --> n11
    n3 --> n7
    n3 --> n9
    n3 --> n11
    n4 --> n11
    n5 --> n11
    n6 --> n5
    n6 --> n11
    n7 --> n9
    n9 --> n11
    n10 --> n11
    click n0 "../modules/GanttChart.md"
    click n1 "../modules/assigneeDisplay.test.md"
    click n2 "../modules/KanbanCard.md"
    click n3 "../modules/PipelineView.md"
    click n4 "../modules/TaskReadView.md"
    click n5 "../modules/TaskRow.md"
    click n6 "../modules/useAgentRowFacts.md"
    click n7 "../modules/usePipelineBoard.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_agent.md"
    click n10 "../modules/types_gantt.md"
    click n11 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [GanttChart](../modules/GanttChart.md) |
| Outbound | [KanbanCard](../modules/KanbanCard.md) |
| Outbound | [PipelineView](../modules/PipelineView.md) |
| Outbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [TaskRow](../modules/TaskRow.md) |
| Outbound | [useAgentRowFacts](../modules/useAgentRowFacts.md) |
| Outbound | [usePipelineBoard](../modules/usePipelineBoard.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
