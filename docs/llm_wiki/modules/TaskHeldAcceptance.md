# TaskHeldAcceptance Module

**Path:** `frontend/src/components/tasks/TaskHeldAcceptance.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskHeldAcceptance.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `Task` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskHeldAcceptance` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskHeldAcceptance.tsx"]
    n1["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n2["frontend/src/types/task.ts"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    click n0 "../modules/TaskHeldAcceptance.md"
    click n1 "../modules/TaskWorkPanel.md"
    click n2 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskHeldAcceptance` | `({ task }: { task: Task })` | — | The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. |
