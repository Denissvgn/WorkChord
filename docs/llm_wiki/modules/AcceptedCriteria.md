# AcceptedCriteria Module

**Path:** `frontend/src/components/tasks/AcceptedCriteria.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/AcceptedCriteria.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `BriefCriterion`, `Task` | Declaration | erased |
| `./closedAcceptance` | `completedProgress` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AcceptedCriteria` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/AcceptedCriteria.tsx"]
    n1["frontend/src/components/tasks/closedAcceptance.ts"]
    n2["frontend/src/components/tasks/TaskReadView.tsx"]
    n3["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n4["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n4
    n1 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n4
    click n0 "../modules/AcceptedCriteria.md"
    click n1 "../modules/closedAcceptance.md"
    click n2 "../modules/TaskReadView.md"
    click n3 "../modules/TaskWorkPanel.md"
    click n4 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [closedAcceptance](../modules/closedAcceptance.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AcceptedCriteria` | `({ task, criteria }: { task: Pick<Task, 'progress'>; criteria: BriefCriterion[] })` | — | The final state of each criterion of a closed, accepted task: met with its evidence, or accepted without it. |
