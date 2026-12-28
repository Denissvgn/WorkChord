# RefusalNextStepNote Module

**Path:** `frontend/src/components/tasks/RefusalNextStepNote.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/RefusalNextStepNote.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `RefusalNextStep` | Declaration | erased |
| `../../utils/refusalSentences` | `inRussian`, `nextStepText`, `stepCommands`, `stepSentence` | — | compiler-dependent |
| `../common/TechnicalDetails` | `TechnicalDetails` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `RefusalNextStepNote` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n1["frontend/src/components/common/TechnicalDetails.tsx"]
    n2["frontend/src/components/tasks/GitHubReadsOffNote.tsx"]
    n3["frontend/src/components/tasks/MergeHoldNote.tsx"]
    n4["frontend/src/components/tasks/PipelineMergeHold.tsx"]
    n5["frontend/src/components/tasks/RefusalNextStepNote.test.tsx"]
    n6["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n7["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n8["frontend/src/components/tasks/TaskRecordProvenance.tsx"]
    n9["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n10["frontend/src/types/task.ts"]
    n11["frontend/src/utils/refusalSentences.ts"]
    n0 --> n6
    n0 --> n10
    n2 --> n6
    n3 --> n6
    n3 --> n10
    n3 --> n11
    n4 --> n1
    n4 --> n6
    n4 --> n10
    n4 --> n11
    n5 --> n6
    n5 --> n10
    n6 --> n1
    n6 --> n10
    n6 --> n11
    n7 --> n1
    n7 --> n6
    n7 --> n10
    n7 --> n11
    n8 --> n6
    n8 --> n10
    n9 --> n1
    n9 --> n3
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n9 --> n11
    n11 --> n10
    click n0 "../modules/TaskRoutingPanel.md"
    click n1 "../modules/TechnicalDetails.md"
    click n2 "../modules/GitHubReadsOffNote.md"
    click n3 "../modules/MergeHoldNote.md"
    click n4 "../modules/PipelineMergeHold.md"
    click n5 "../modules/RefusalNextStepNote.test.md"
    click n6 "../modules/RefusalNextStepNote.md"
    click n7 "../modules/TaskOwnerAcceptance.md"
    click n8 "../modules/TaskRecordProvenance.md"
    click n9 "../modules/TaskWorkPanel.md"
    click n10 "../modules/types_task.md"
    click n11 "../modules/refusalSentences.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Inbound | [GitHubReadsOffNote](../modules/GitHubReadsOffNote.md) |
| Inbound | [MergeHoldNote](../modules/MergeHoldNote.md) |
| Inbound | [PipelineMergeHold](../modules/PipelineMergeHold.md) |
| Inbound | [RefusalNextStepNote.test](../modules/RefusalNextStepNote.test.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskRecordProvenance](../modules/TaskRecordProvenance.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [TechnicalDetails](../modules/TechnicalDetails.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [refusalSentences](../modules/refusalSentences.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `RefusalNextStepNote` | `({ step, className }: { step: RefusalNextStep; className?: string })` | — | What a person may do about a refusal, set beside the refusal. The sentence says what to do; the commands name the |
