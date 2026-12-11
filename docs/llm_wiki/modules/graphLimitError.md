# graphLimitError Module

**Path:** `frontend/src/utils/graphLimitError.ts`

## Description

_Auto-generated from `frontend/src/utils/graphLimitError.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `isGraphLimitError` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx"]
    n1["frontend/src/components/tasks/PipelineView.tsx"]
    n2["frontend/src/components/tasks/TaskList.tsx"]
    n3["frontend/src/components/tasks/usePipeline.ts"]
    n4["frontend/src/components/tasks/usePipelineBoard.ts"]
    n5["frontend/src/utils/graphLimitError.ts"]
    n0 --> n5
    n1 --> n4
    n1 --> n5
    n2 --> n5
    n3 --> n5
    n4 --> n5
    click n0 "../modules/KanbanBoard.md"
    click n1 "../modules/PipelineView.md"
    click n2 "../modules/TaskList.md"
    click n3 "../modules/usePipeline.md"
    click n4 "../modules/usePipelineBoard.md"
    click n5 "../modules/graphLimitError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [KanbanBoard](../modules/KanbanBoard.md) |
| Inbound | [PipelineView](../modules/PipelineView.md) |
| Inbound | [TaskList](../modules/TaskList.md) |
| Inbound | [usePipeline](../modules/usePipeline.md) |
| Inbound | [usePipelineBoard](../modules/usePipelineBoard.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isGraphLimitError` | `(error: unknown)` | — | — |
