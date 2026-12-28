# TechnicalDetails Module

**Path:** `frontend/src/components/common/TechnicalDetails.tsx`

## Description

_Auto-generated from `frontend/src/components/common/TechnicalDetails.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../utils/describeRefusal` | `RefusalDetails` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TechnicalDetails` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/TechnicalDetails.tsx"]
    n1["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n2["frontend/src/components/tasks/PipelineMergeHold.tsx"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n4["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n5["frontend/src/components/tasks/TaskRecordAcceptance.tsx"]
    n6["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n7["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n8["frontend/src/utils/describeRefusal.ts"]
    n0 --> n8
    n1 --> n0
    n1 --> n8
    n2 --> n0
    n2 --> n3
    n3 --> n0
    n4 --> n0
    n4 --> n3
    n4 --> n8
    n5 --> n0
    n5 --> n8
    n6 --> n0
    n6 --> n8
    n7 --> n0
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n8
    click n0 "../modules/TechnicalDetails.md"
    click n1 "../modules/GitHubReconciliationPanel.md"
    click n2 "../modules/PipelineMergeHold.md"
    click n3 "../modules/RefusalNextStepNote.md"
    click n4 "../modules/TaskOwnerAcceptance.md"
    click n5 "../modules/TaskRecordAcceptance.md"
    click n6 "../modules/TaskTimelinePanel.md"
    click n7 "../modules/TaskWorkPanel.md"
    click n8 "../modules/describeRefusal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Inbound | [PipelineMergeHold](../modules/PipelineMergeHold.md) |
| Inbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskRecordAcceptance](../modules/TaskRecordAcceptance.md) |
| Inbound | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [describeRefusal](../modules/describeRefusal.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TechnicalDetails` | `({ details }: { details: RefusalDetails \| null \| undefined })` | — | The server's code and sentence, closed until someone who helps with the problem needs them. |
