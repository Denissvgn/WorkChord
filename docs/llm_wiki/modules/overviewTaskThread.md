# overviewTaskThread Module

**Path:** `frontend/src/features/overview/overviewTaskThread.ts`

## Description

_Auto-generated from `frontend/src/features/overview/overviewTaskThread.ts`._

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OVERVIEW_TASK_ORIGIN`, `OVERVIEW_TASK_ORIGIN_PARAM`, `OVERVIEW_TASK_PARAM`, `OVERVIEW_TASK_RETURN_PARAM`, `OVERVIEW_TASK_THREAD_PARAM`, `OVERVIEW_TASK_THREAD_SOURCES`, `OverviewTaskThreadSource`, `overviewTaskDrawerHref`, `overviewTaskReturnFocusId`, `overviewTaskThreadSource`, `positiveTaskId` |
| Constants | `OVERVIEW_TASK_PARAM`, `OVERVIEW_TASK_ORIGIN_PARAM`, `OVERVIEW_TASK_ORIGIN`, `OVERVIEW_TASK_RETURN_PARAM`, `OVERVIEW_TASK_THREAD_PARAM`, `OVERVIEW_TASK_THREAD_SOURCES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/overview/OverviewTaskReturnBar.tsx"]
    n1["frontend/src/components/planning/PlanAgentDefinitionSection.tsx"]
    n2["frontend/src/components/tasks/DefinitionReasonsChip.tsx"]
    n3["frontend/src/features/overview/overviewTaskThread.ts"]
    n4["frontend/src/features/scope/scopedPages.test.tsx"]
    n5["frontend/src/pages/OverviewPage.tsx"]
    n6["frontend/src/pages/TasksPage.tsx"]
    n0 --> n3
    n1 --> n3
    n2 --> n3
    n4 --> n3
    n4 --> n6
    n5 --> n3
    n6 --> n0
    n6 --> n3
    click n0 "../modules/OverviewTaskReturnBar.md"
    click n1 "../modules/PlanAgentDefinitionSection.md"
    click n2 "../modules/DefinitionReasonsChip.md"
    click n3 "../modules/overviewTaskThread.md"
    click n4 "../modules/scopedPages.test.md"
    click n5 "../modules/OverviewPage.md"
    click n6 "../modules/TasksPage.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [OverviewTaskReturnBar](../modules/OverviewTaskReturnBar.md) |
| Inbound | [PlanAgentDefinitionSection](../modules/PlanAgentDefinitionSection.md) |
| Inbound | [DefinitionReasonsChip](../modules/DefinitionReasonsChip.md) |
| Inbound | [scopedPages.test](../modules/scopedPages.test.md) |
| Inbound | [OverviewPage](../modules/OverviewPage.md) |
| Inbound | [TasksPage](../modules/TasksPage.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [OverviewTaskThreadSource](../entities/OverviewTaskThreadSource.md) | Type alias | 8 | `typeof OVERVIEW_TASK_THREAD_SOURCES[number]` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `positiveTaskId` | `(value: string \| null) -> number \| null` | — | — |
| `overviewTaskThreadSource` | `(value: string \| null) -> OverviewTaskThreadSource \| null` | — | — |
| `overviewTaskReturnFocusId` | `(taskId: number)` | — | — |
| `overviewTaskDrawerHref` | `(taskId: number, source: OverviewTaskThreadSource)` | — | — |
