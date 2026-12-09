# TeamMemberProfileMergeConflict

**Location:** `frontend/src/types/team.ts:80`
**Kind:** Interface
**Bases:** —
**Module:** [types_team](../modules/types_team.md)

## Description

One finding of a profile merge preview; a blocking one must be resolved before the merge applies.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `code` | `string` | Yes | — | — |
| `blocking` | `boolean` | Yes | — | — |
| `message` | `string` | Yes | — | — |
| `iteration_id` | `number \| null` | No | — | — |
| `iteration_name` | `string \| null` | No | — | — |
| `row_ids` | `number[]` | Yes | — | — |
| `details` | `Record<string, unknown>` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamMemberProfileMergeConflict (frontend/src/types/team.ts)"]
    n1["frontend/src/components/team/ProfileMergeDialog.tsx"]
    n1 --> n0
    click n0 "../modules/types_team.md"
    click n1 "../modules/ProfileMergeDialog.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_team](../modules/types_team.md) | 0 | `blocking`, `code`, `details`, `iteration_id`, `iteration_name`, `message`, `row_ids` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProfileMergeDialog` | import | [ProfileMergeDialog](../modules/ProfileMergeDialog.md) | — |
