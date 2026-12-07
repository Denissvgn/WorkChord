# TaskProgressHistoryEntry

**Location:** `frontend/src/types/task.ts:549`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskProgressHistoryEntry` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `task_version` | `number` | Yes | — | — |
| `brief_revision` | `number` | Yes | — | — |
| `artifact_revision` | `number` | Yes | — | — |
| `principal_id` | `number \| null` | Yes | — | — |
| `criterion_texts` | `{ criterion_id: string; criterion_revision: number; text: string }[]` | No | — | — |
| `payload` | <pre><code>TaskProgress &#38; &#123; candidate&#63;&#58; &#123; assignment&#95;id&#58; number&#59; run&#95;id&#58; number&#59; commit&#95;url&#58; string &#124; null&#59;&#10;        commit&#95;urls&#58; string&#91;&#93;&#59; pr&#95;url&#58; string &#124; null&#59; base&#95;commit&#95;url&#58; string &#124; null &#125; &#125;</code></pre> | Yes | — | — |
| `created_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskProgressHistoryEntry (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/TaskEvidenceHistory.tsx"]
    n2["frontend/src/services/taskService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskEvidenceHistory.md"
    click n2 "../modules/taskService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `artifact_revision`, `brief_revision`, `created_at`, `criterion_texts`, `id`, `payload`, `principal_id`, `task_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskEvidenceHistory` | import | [TaskEvidenceHistory](../modules/TaskEvidenceHistory.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
