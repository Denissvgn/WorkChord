# refusalSentences Module

**Path:** `frontend/src/utils/refusalSentences.ts`

## Description

_Auto-generated from `frontend/src/utils/refusalSentences.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../types/task` | `RefusalNextStep` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `MERGE_STEP_KIND`, `githubErrorSentences`, `inRussian`, `knownText`, `mergeCase`, `mergeNext`, `mergeSentences`, `nextStepText`, `refusalSentence`, `reviewOnlyRefusalSentence`, `stepCommands`, `stepSentence`, `withNamedTask` |
| Constants | `TEXTS`, `MERGE_STEP_KIND`, `WITHOUT_COMMANDS`, `ENDS_WITH_CATCH_UP`, `NAMED_IN_DETAILS`, `SHARED_CODES` |
| Module calls | `WITHOUT_COMMANDS = Set`, `ENDS_WITH_CATCH_UP = Set`, `NAMED_IN_DETAILS = Set`, `SHARED_CODES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/GitHubReconciliationPanel.tsx"]
    n1["frontend/src/components/tasks/MergeHoldNote.tsx"]
    n2["frontend/src/components/tasks/PipelineMergeHold.tsx"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n4["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n5["frontend/src/components/tasks/TaskTimelinePanel.tsx"]
    n6["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n7["frontend/src/i18n/i18n.ts"]
    n8["frontend/src/types/task.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n10["frontend/src/utils/describeRefusal.ts"]
    n11["frontend/src/utils/refusalSentences.ts"]
    n0 --> n8
    n0 --> n9
    n0 --> n10
    n0 --> n11
    n1 --> n3
    n1 --> n8
    n1 --> n11
    n2 --> n3
    n2 --> n8
    n2 --> n11
    n3 --> n8
    n3 --> n11
    n4 --> n3
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n6 --> n1
    n6 --> n3
    n6 --> n4
    n6 --> n8
    n6 --> n9
    n6 --> n10
    n6 --> n11
    n9 --> n7
    n9 --> n8
    n9 --> n11
    n10 --> n7
    n10 --> n8
    n10 --> n9
    n10 --> n11
    n11 --> n7
    n11 --> n8
    click n0 "../modules/GitHubReconciliationPanel.md"
    click n1 "../modules/MergeHoldNote.md"
    click n2 "../modules/PipelineMergeHold.md"
    click n3 "../modules/RefusalNextStepNote.md"
    click n4 "../modules/TaskOwnerAcceptance.md"
    click n5 "../modules/TaskTimelinePanel.md"
    click n6 "../modules/TaskWorkPanel.md"
    click n7 "../modules/i18n.md"
    click n8 "../modules/types_task.md"
    click n9 "../modules/apiError.md"
    click n10 "../modules/describeRefusal.md"
    click n11 "../modules/refusalSentences.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GitHubReconciliationPanel](../modules/GitHubReconciliationPanel.md) |
| Inbound | [MergeHoldNote](../modules/MergeHoldNote.md) |
| Inbound | [PipelineMergeHold](../modules/PipelineMergeHold.md) |
| Inbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Inbound | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) |
| Inbound | [TaskTimelinePanel](../modules/TaskTimelinePanel.md) |
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Inbound | [apiError](../modules/apiError.md) |
| Inbound | [describeRefusal](../modules/describeRefusal.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [types_task](../modules/types_task.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `inRussian` | `()` | — | — |
| `knownText` | `(key: string) -> string \| null` | — | — |
| `mergeCase` | `(remedy?: string \| null)` | — | What is so about a held delivery merge, or null for a remedy this page does not know. |
| `mergeNext` | `(remedy?: string \| null, reads?: string \| null) -> string \| null` | — | What to do about it, or null for a remedy or a cause this page does not know. |
| `mergeSentences` | `(step?: RefusalNextStep \| null) -> string \| null` | — | The whole advice of a merge hold, for a place that shows no next-step note beside it. |
| `stepSentence` | `(step: RefusalNextStep)` | — | The page's own sentence for a next step, or null when it has none. |
| `nextStepText` | `(step: RefusalNextStep)` | — | — |
| `stepCommands` | `(step: RefusalNextStep)` | — | — |
| `refusalSentence` | `(code: string, step?: RefusalNextStep \| null) -> string \| null` | — | The page's sentence for why a review or acceptance is refused, or null when it has none. |
| `withNamedTask` | `(code: string, sentence: string)` | — | The sentence, saying where the task it speaks of is named; only for a place that shows the technical details. |
| `reviewOnlyRefusalSentence` | `(code: string, step?: RefusalNextStep \| null) -> string \| null` | — | The sentence for a refusal wherever it is shown: only codes that always mean a refused review or merge. |
| `githubErrorSentences` | `(code?: string \| null)` | — | What a failed read of GitHub was: `what` happened and the `advice`. A code the page does not know reads as failed. |
