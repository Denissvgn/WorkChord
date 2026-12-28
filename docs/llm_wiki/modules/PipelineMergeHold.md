# PipelineMergeHold Module

**Path:** `frontend/src/components/tasks/PipelineMergeHold.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/PipelineMergeHold.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `TaskMergeHold` | Declaration | erased |
| `../../utils/refusalSentences` | `inRussian`, `knownText` | — | compiler-dependent |
| `../common/TechnicalDetails` | `TechnicalDetails` | — | compiler-dependent |
| `./RefusalNextStepNote` | `RefusalNextStepNote` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PipelineMergeHold` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/TechnicalDetails.tsx"]
    n1["frontend/src/components/tasks/PipelineMergeHold.tsx"]
    n2["frontend/src/components/tasks/PipelineView.tsx"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n4["frontend/src/types/task.ts"]
    n5["frontend/src/utils/refusalSentences.ts"]
    n1 --> n0
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n1
    n2 --> n4
    n3 --> n0
    n3 --> n4
    n3 --> n5
    n5 --> n4
    click n0 "../modules/TechnicalDetails.md"
    click n1 "../modules/PipelineMergeHold.md"
    click n2 "../modules/PipelineView.md"
    click n3 "../modules/RefusalNextStepNote.md"
    click n4 "../modules/types_task.md"
    click n5 "../modules/refusalSentences.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PipelineView](../modules/PipelineView.md) |
| Outbound | [TechnicalDetails](../modules/TechnicalDetails.md) |
| Outbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [refusalSentences](../modules/refusalSentences.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PipelineMergeHold` | `({ taskId, hold }: { taskId: number; hold: TaskMergeHold })` | — | Why Implemented work waits for its merge, and what to do about it. |
