# TaskMergeHold

**Location:** `frontend/src/types/task.ts:101`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

Why Implemented work waits for its delivery pull request before it can be accepted.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `code` | `'delivery_merge_pending'` | Yes | — | — |
| `reason` | `'draft' \| 'open' \| 'closed_unmerged' \| 'unconfirmed' \| 'not_linked' \| 'wrong_target' \| 'stale_head' \| 'too_many_links'` | Yes | — | — |
| `message` | `string` | Yes | — | — |
| `pull_request` | `string \| null` | No | — | — |
| `external_key` | `string \| null` | No | — | — |
| `next_step` | `RefusalNextStep \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskMergeHold (frontend/src/types/task.ts)"]
    n1["PipelineMergeHold (frontend/src/components/tasks/PipelineMergeHold.tsx)"]
    n1 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/PipelineMergeHold.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `code`, `external_key`, `message`, `next_step`, `pull_request`, `reason` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PipelineMergeHold` | type_reference | [PipelineMergeHold](../modules/PipelineMergeHold.md) | — |
