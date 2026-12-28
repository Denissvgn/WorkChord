# TaskHeldAcceptance Module

**Path:** `frontend/src/components/tasks/TaskHeldAcceptance.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskHeldAcceptance.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `Task` | Declaration | erased |
| `./MergeHoldNote` | `MergeHoldNote` | — | compiler-dependent |
| `./heldAcceptance` | `heldAcceptanceOf` | — | compiler-dependent |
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
    n0["frontend/src/components/tasks/deliveryCases.test.tsx"]
    n1["frontend/src/components/tasks/deliveryLabels.test.tsx"]
    n2["frontend/src/components/tasks/heldAcceptance.ts"]
    n3["frontend/src/components/tasks/MergeHoldNote.tsx"]
    n4["frontend/src/components/tasks/TaskHeldAcceptance.tsx"]
    n5["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n6["frontend/src/types/task.ts"]
    n0 --> n4
    n0 --> n6
    n1 --> n4
    n1 --> n6
    n2 --> n6
    n3 --> n6
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    click n0 "../modules/deliveryCases.test.md"
    click n1 "../modules/deliveryLabels.test.md"
    click n2 "../modules/heldAcceptance.md"
    click n3 "../modules/MergeHoldNote.md"
    click n4 "../modules/TaskHeldAcceptance.md"
    click n5 "../modules/TaskWorkPanel.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [deliveryCases.test](../modules/deliveryCases.test.md) |
| Inbound | [deliveryLabels.test](../modules/deliveryLabels.test.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [heldAcceptance](../modules/heldAcceptance.md) |
| Outbound | [MergeHoldNote](../modules/MergeHoldNote.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskHeldAcceptance` | `({ task }: { task: Task })` | — | The pending approval of Implemented work that waits for its delivery merge: accepted, awaiting merge. |
