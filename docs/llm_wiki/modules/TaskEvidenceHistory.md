# TaskEvidenceHistory Module

**Path:** `frontend/src/components/tasks/TaskEvidenceHistory.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskEvidenceHistory.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskBrief`, `TaskProgressHistoryEntry` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../../utils/safeUrl` | `safeExternalHref` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskEvidenceHistory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/QueryState.tsx"]
    n1["frontend/src/components/tasks/TaskEvidenceHistory.test.tsx"]
    n2["frontend/src/components/tasks/TaskEvidenceHistory.tsx"]
    n3["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n4["frontend/src/services/taskService.ts"]
    n5["frontend/src/types/task.ts"]
    n6["frontend/src/utils/formatDate.ts"]
    n7["frontend/src/utils/safeUrl.ts"]
    n1 --> n2
    n1 --> n4
    n1 --> n5
    n2 --> n0
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n0
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n4 --> n5
    click n0 "../modules/QueryState.md"
    click n1 "../modules/TaskEvidenceHistory.test.md"
    click n2 "../modules/TaskEvidenceHistory.md"
    click n3 "../modules/TaskWorkPanel.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/types_task.md"
    click n6 "../modules/formatDate.md"
    click n7 "../modules/safeUrl.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskEvidenceHistory.test](../modules/TaskEvidenceHistory.test.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [formatDate](../modules/formatDate.md) |
| Outbound | [safeUrl](../modules/safeUrl.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskEvidenceHistory` | `({ task }: { task: Task })` | — | — |
