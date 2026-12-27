# RefusalNextStepNote Module

**Path:** `frontend/src/components/tasks/RefusalNextStepNote.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/RefusalNextStepNote.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `RefusalNextStep` | Declaration | erased |
| `i18next` | `TFunction` | Declaration | erased |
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
    n1["frontend/src/components/tasks/GitHubReadsOffNote.tsx"]
    n2["frontend/src/components/tasks/RefusalNextStepNote.test.tsx"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n4["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n5["frontend/src/components/tasks/TaskRecordProvenance.tsx"]
    n6["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n7["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n7
    n1 --> n3
    n2 --> n3
    n2 --> n7
    n3 --> n7
    n4 --> n3
    n4 --> n7
    n5 --> n3
    n5 --> n7
    n6 --> n3
    n6 --> n4
    n6 --> n5
    n6 --> n7
    click n0 "../modules/TaskRoutingPanel.md"
    click n1 "../modules/GitHubReadsOffNote.md"
    click n2 "../modules/RefusalNextStepNote.test.md"
    click n3 "../modules/RefusalNextStepNote.md"
    click n4 "../modules/TaskOwnerAcceptance.md"
    click n5 "../modules/TaskRecordProvenance.md"
    click n6 "../modules/TaskWorkPanel.md"
    click n7 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) |
| Inbound | [GitHubReadsOffNote](../modules/GitHubReadsOffNote.md) |
| Inbound | [RefusalNextStepNote.test](../modules/RefusalNextStepNote.test.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskRecordProvenance](../modules/TaskRecordProvenance.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `RefusalNextStepNote` | `({ step, className }: { step: RefusalNextStep; className?: string })` | — | What a person may do about a refusal, set beside the refusal. The sentence says what to do; the commands name the |
