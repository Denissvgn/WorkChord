# MergeHoldNote Module

**Path:** `frontend/src/components/tasks/MergeHoldNote.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/MergeHoldNote.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `RefusalNextStep` | Declaration | erased |
| `../../utils/refusalSentences` | `mergeCase` | — | compiler-dependent |
| `./RefusalNextStepNote` | `RefusalNextStepNote` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `MergeHoldNote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/MergeHoldNote.tsx"]
    n1["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n2["frontend/src/components/tasks/TaskHeldAcceptance.tsx"]
    n3["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n4["frontend/src/types/task.ts"]
    n5["frontend/src/utils/refusalSentences.ts"]
    n0 --> n1
    n0 --> n4
    n0 --> n5
    n1 --> n4
    n1 --> n5
    n2 --> n0
    n2 --> n4
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n5 --> n4
    click n0 "../modules/MergeHoldNote.md"
    click n1 "../modules/RefusalNextStepNote.md"
    click n2 "../modules/TaskHeldAcceptance.md"
    click n3 "../modules/TaskWorkPanel.md"
    click n4 "../modules/types_task.md"
    click n5 "../modules/refusalSentences.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskHeldAcceptance](../modules/TaskHeldAcceptance.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [refusalSentences](../modules/refusalSentences.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `MergeHoldNote` | `({ step }: { step: RefusalNextStep })` | — | Why the delivery merge is not verified, and what to do about it. |
