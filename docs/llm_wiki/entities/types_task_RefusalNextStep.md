# RefusalNextStep

**Location:** `frontend/src/types/task.ts:807`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

What a person or agent may do about a refusal, from the server's one refusal catalogue.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `kind` | `string` | Yes | — | — |
| `authority` | `string` | Yes | — | — |
| `message` | `string` | Yes | — | — |
| `commands` | `Record<string, string>` | Yes | — | — |
| `ui_action` | `'record_provenance' \| 'accept_as_owner' \| null` | Yes | — | — |
| `remedy` | `string \| null` | No | — | — |
| `reads` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RefusalNextStep (frontend/src/types/task.ts)"]
    n1["frontend/src/components/agent/TaskRoutingPanel.tsx"]
    n2["MergeHoldNote (frontend/src/components/tasks/MergeHoldNote.tsx)"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.test.tsx"]
    n4["RefusalNextStepNote (frontend/src/components/tasks/RefusalNextStepNote.tsx)"]
    n5["frontend/src/components/tasks/TaskRefusalNextSteps.test.tsx"]
    n6["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n7["getApiNextStep (frontend/src/utils/apiError.ts)"]
    n8["describeBlocker (frontend/src/utils/describeRefusal.ts)"]
    n9["mergeSentences (frontend/src/utils/refusalSentences.ts)"]
    n10["nextStepText (frontend/src/utils/refusalSentences.ts)"]
    n11["refusalSentence (frontend/src/utils/refusalSentences.ts)"]
    n12["reviewOnlyRefusalSentence (frontend/src/utils/refusalSentences.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskRoutingPanel.md"
    click n2 "../modules/MergeHoldNote.md"
    click n3 "../modules/RefusalNextStepNote.test.md"
    click n4 "../modules/RefusalNextStepNote.md"
    click n5 "../modules/TaskRefusalNextSteps.test.md"
    click n6 "../modules/TaskWorkPanel.md"
    click n7 "../modules/apiError.md"
    click n8 "../modules/describeRefusal.md"
    click n9 "../modules/refusalSentences.md"
    click n10 "../modules/refusalSentences.md"
    click n11 "../modules/refusalSentences.md"
    click n12 "../modules/refusalSentences.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `authority`, `commands`, `kind`, `message`, `reads`, `remedy`, `ui_action` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskRoutingPanel` | import | [TaskRoutingPanel](../modules/TaskRoutingPanel.md) | — |
| `MergeHoldNote` | type_reference | [MergeHoldNote](../modules/MergeHoldNote.md) | — |
| `RefusalNextStepNote.test` | import | [RefusalNextStepNote.test](../modules/RefusalNextStepNote.test.md) | — |
| `RefusalNextStepNote` | type_reference | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) | — |
| `TaskRefusalNextSteps.test` | import | [TaskRefusalNextSteps.test](../modules/TaskRefusalNextSteps.test.md) | — |
| `TaskWorkPanel` | import | [TaskWorkPanel](../modules/TaskWorkPanel.md) | — |
| `getApiNextStep` | type_reference | [apiError](../modules/apiError.md) | — |
| `describeBlocker` | type_reference | [describeRefusal](../modules/describeRefusal.md) | — |
| `mergeSentences` | type_reference | [refusalSentences](../modules/refusalSentences.md) | — |
| `nextStepText` | type_reference | [refusalSentences](../modules/refusalSentences.md) | — |
| `refusalSentence` | type_reference | [refusalSentences](../modules/refusalSentences.md) | — |
| `reviewOnlyRefusalSentence` | type_reference | [refusalSentences](../modules/refusalSentences.md) | — |

> References: showing 12 of 14 logical references; 2 omitted by the 12-row generated summary limit.
