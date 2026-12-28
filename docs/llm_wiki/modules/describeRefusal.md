# describeRefusal Module

**Path:** `frontend/src/utils/describeRefusal.ts`

## Description

_Auto-generated from `frontend/src/utils/describeRefusal.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../types/task` | `RefusalNextStep` | Declaration | erased |
| `./apiError` | `getApiNextStep`, `normalizeApiError` | — | compiler-dependent |
| `./refusalSentences` | `inRussian`, `mergeSentences`, `refusalSentence`, `withNamedTask` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DescribedRefusal`, `RefusalDetails`, `describeBlocker`, `describeFailedRead`, `describeRefusal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/TechnicalDetails.tsx"]
    n1["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n2["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n3["frontend/src/components/tasks/TaskRecordAcceptance.tsx"]
    n4["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n5["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n6["frontend/src/i18n/i18n.ts"]
    n7["frontend/src/types/task.ts"]
    n8["frontend/src/utils/apiError.ts"]
    n9["frontend/src/utils/describeRefusal.ts"]
    n10["frontend/src/utils/refusalSentences.ts"]
    n0 --> n9
    n1 --> n0
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n2 --> n0
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n3 --> n0
    n3 --> n7
    n3 --> n9
    n4 --> n0
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n5 --> n0
    n5 --> n2
    n5 --> n3
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n8 --> n6
    n8 --> n7
    n8 --> n10
    n9 --> n6
    n9 --> n7
    n9 --> n8
    n9 --> n10
    n10 --> n6
    n10 --> n7
    click n0 "../modules/TechnicalDetails.md"
    click n1 "../modules/GitHubReconciliationPanel.md"
    click n2 "../modules/TaskOwnerAcceptance.md"
    click n3 "../modules/TaskRecordAcceptance.md"
    click n4 "../modules/TaskTimelinePanel.md"
    click n5 "../modules/TaskWorkPanel.md"
    click n6 "../modules/i18n.md"
    click n7 "../modules/types_task.md"
    click n8 "../modules/apiError.md"
    click n9 "../modules/describeRefusal.md"
    click n10 "../modules/refusalSentences.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TechnicalDetails](../modules/TechnicalDetails.md) |
| Inbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskRecordAcceptance](../modules/TaskRecordAcceptance.md) |
| Inbound | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [refusalSentences](../modules/refusalSentences.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [RefusalDetails](../entities/RefusalDetails.md) | Interface | 7 | — | The server's own words, kept where support can read them when the page says something else. |
| [DescribedRefusal](../entities/DescribedRefusal.md) | Interface | 9 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `describeBlocker` | `(blocker: { code: string; message: string; next_step?: RefusalNextStep \| null }) -> DescribedRefusal` | — | A blocker of a review or acceptance, in the person's language. |
| `describeRefusal` | `(error: unknown, fallback: string) -> DescribedRefusal` | — | A refused review, rejection, owner acceptance or acceptance record. |
| `describeFailedRead` | `(error: unknown, fallback: string) -> DescribedRefusal` | — | A refused read of GitHub asked for by the person: English keeps the server's words. |
