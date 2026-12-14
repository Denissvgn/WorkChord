# TeamReviewRecord

**Location:** `frontend/src/services/operatingTeamService.ts:35`
**Kind:** Interface
**Bases:** —
**Module:** [operatingTeamService](../modules/operatingTeamService.md)

## Description

_Auto-generated from `TeamReviewRecord` in `frontend/src/services/operatingTeamService.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `description` | `string \| null` | No | — | — |
| `initiative_name` | `string \| null` | No | — | — |
| `project_id` | `number \| null` | No | — | — |
| `project_name` | `string \| null` | No | — | — |
| `iteration_id` | `number \| null` | No | — | — |
| `iteration_name` | `string \| null` | No | — | — |
| `role` | `string \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TeamReviewRecord (frontend/src/services/operatingTeamService.ts)"]
    n1["frontend/src/components/team/TeamReview.tsx"]
    n1 --> n0
    click n0 "../modules/operatingTeamService.md"
    click n1 "../modules/TeamReview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [operatingTeamService](../modules/operatingTeamService.md) | 0 | `description`, `id`, `initiative_name`, `iteration_id`, `iteration_name`, `name`, `project_id`, `project_name`, `role` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TeamReview` | import | [TeamReview](../modules/TeamReview.md) | — |
