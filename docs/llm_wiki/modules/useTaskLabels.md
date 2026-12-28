# useTaskLabels Module

**Path:** `frontend/src/components/tasks/useTaskLabels.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/useTaskLabels.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/labelService` | `labelService` | — | compiler-dependent |
| `../../types/label` | `Label` | Declaration | erased |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useMemo` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useTaskLabels` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskLabelNotice.tsx"]
    n1["frontend/src/components/tasks/TaskList.tsx"]
    n2["frontend/src/components/tasks/useTaskLabels.ts"]
    n3["frontend/src/services/labelService.ts"]
    n4["frontend/src/types/label.ts"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n4
    n2 --> n3
    n2 --> n4
    n3 --> n4
    click n0 "../modules/TaskLabelNotice.md"
    click n1 "../modules/TaskList.md"
    click n2 "../modules/useTaskLabels.md"
    click n3 "../modules/labelService.md"
    click n4 "../modules/types_label.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskLabelNotice](../modules/TaskLabelNotice.md) |
| Inbound | [TaskList](../modules/TaskList.md) |
| Outbound | [labelService](../modules/labelService.md) |
| Outbound | [types_label](../modules/types_label.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useTaskLabels` | `()` | — | The label lookups of the task list. Neither decides whether the tasks show. |
