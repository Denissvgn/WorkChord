# closedAcceptance Module

**Path:** `frontend/src/components/tasks/closedAcceptance.ts`

## Description

_Auto-generated from `frontend/src/components/tasks/closedAcceptance.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `BriefCriterion`, `Task` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `completedProgress`, `isClosedAccepted` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/AcceptedCriteria.tsx"]
    n1["frontend/src/components/tasks/closedAcceptance.ts"]
    n2["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n3["frontend/src/components/tasks/TaskReadView.tsx"]
    n4["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n5["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n5
    n1 --> n5
    n2 --> n1
    n2 --> n5
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n5
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    click n0 "../modules/AcceptedCriteria.md"
    click n1 "../modules/closedAcceptance.md"
    click n2 "../modules/TaskOwnerAcceptance.md"
    click n3 "../modules/TaskReadView.md"
    click n4 "../modules/TaskWorkPanel.md"
    click n5 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AcceptedCriteria](../modules/AcceptedCriteria.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isClosedAccepted` | `(task: Pick<Task, 'status' \| 'accepted_at'>)` | — | Whether a task is closed as accepted. Its criteria are final: an accepted review records no result per criterion, |
| `completedProgress` | `(task: Pick<Task, 'progress'>, criterion: Pick<BriefCriterion, 'id' \| 'revision'>)` | — | The completed progress recorded for the criterion's current revision, if any. |
