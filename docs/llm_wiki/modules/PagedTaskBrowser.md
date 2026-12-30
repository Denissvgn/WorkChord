# PagedTaskBrowser Module

**Path:** `frontend/src/components/tasks/PagedTaskBrowser.tsx`

## Description

The complete-graph error offers ID-ordered task browsing with independent search/status controls and explicit load-more. Loaded references are advisory; planning filters and structural decisions require complete context. URL task selection survives continuation and opens the shared guarded editor. Failed reads hide cached private rows and requests honor cancellation.

_Auto-generated from `frontend/src/components/tasks/PagedTaskBrowser.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../components/feedback/LiveWindowStatus` | `LiveWindowStatus` | — | compiler-dependent |
| `../../features/useLiveWindow` | `useLiveWindow` | — | compiler-dependent |
| `../../navigation/useCurrentAddress` | `useChangeSearchParams` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../utils/taskState` | `stateOf` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PagedTaskBrowser` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Select.tsx"]
    n2["frontend/src/components/feedback/LiveWindowStatus.tsx"]
    n3["frontend/src/components/feedback/QueryState.tsx"]
    n4["frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx"]
    n5["frontend/src/components/tasks/PagedTaskBrowser.test.tsx"]
    n6["frontend/src/components/tasks/PagedTaskBrowser.tsx"]
    n7["frontend/src/components/tasks/TaskList.tsx"]
    n8["frontend/src/features/useLiveWindow.ts"]
    n9["frontend/src/navigation/useCurrentAddress.ts"]
    n10["frontend/src/services/taskService.ts"]
    n11["frontend/src/utils/taskState.ts"]
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n4 --> n3
    n4 --> n6
    n4 --> n10
    n4 --> n11
    n5 --> n6
    n6 --> n0
    n6 --> n1
    n6 --> n2
    n6 --> n3
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n7 --> n0
    n7 --> n3
    n7 --> n6
    n7 --> n9
    n7 --> n10
    n7 --> n11
    click n0 "../modules/Button.md"
    click n1 "../modules/Select.md"
    click n2 "../modules/LiveWindowStatus.md"
    click n3 "../modules/QueryState.md"
    click n4 "../modules/KanbanBoard.md"
    click n5 "../modules/PagedTaskBrowser.test.md"
    click n6 "../modules/PagedTaskBrowser.md"
    click n7 "../modules/TaskList.md"
    click n8 "../modules/useLiveWindow.md"
    click n9 "../modules/useCurrentAddress.md"
    click n10 "../modules/taskService.md"
    click n11 "../modules/taskState.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [KanbanBoard](../modules/KanbanBoard.md) |
| Inbound | [PagedTaskBrowser.test](../modules/PagedTaskBrowser.test.md) |
| Inbound | [TaskList](../modules/TaskList.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [LiveWindowStatus](../modules/LiveWindowStatus.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [useLiveWindow](../modules/useLiveWindow.md) |
| Outbound | [useCurrentAddress](../modules/useCurrentAddress.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [taskState](../modules/taskState.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PagedTaskBrowser` | `({ iterationId }: { iterationId: number })` | — | — |
