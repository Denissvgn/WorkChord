# heldAcceptance Module

**Path:** `frontend/src/components/tasks/heldAcceptance.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/heldAcceptance.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/deliveryState` | `deliveryStateOf`, `reviewUnknown` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `heldAcceptanceOf` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/heldAcceptance.ts"]
    n1["frontend/src/components/tasks/TaskHeldAcceptance.tsx"]
    n2["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n3["frontend/src/features/deliveryState.ts"]
    n4["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n4
    n1 --> n0
    n1 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n4
    n3 --> n4
    click n0 "../modules/heldAcceptance.md"
    click n1 "../modules/TaskHeldAcceptance.md"
    click n2 "../modules/TaskWorkPanel.md"
    click n3 "../modules/deliveryState.md"
    click n4 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskHeldAcceptance](../modules/TaskHeldAcceptance.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [deliveryState](../modules/deliveryState.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `heldAcceptanceOf` | `(task: Task)` | — | What the pending approval of Implemented work shows: why it lapsed, or the next step of the merge it waits for. |
