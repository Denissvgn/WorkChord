# ReleaseHistoryEntry

**Location:** `frontend/src/types/release.ts:58`
**Kind:** Interface
**Bases:** —
**Module:** [types_release](../modules/types_release.md)

## Description

_Auto-generated from `ReleaseHistoryEntry` in `frontend/src/types/release.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `kind` | `'moved' \| 'archived' \| string` | Yes | — | — |
| `from_project_id` | `number \| null` | No | — | — |
| `to_project_id` | `number \| null` | No | — | — |
| `reason` | `string \| null` | No | — | — |
| `details` | `Record<string, unknown>` | Yes | — | — |
| `recorded_by_principal_id` | `number \| null` | No | — | — |
| `recorded_by_actor_id` | `number \| null` | No | — | — |
| `source` | `string \| null` | No | — | — |
| `created_at` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseHistoryEntry (frontend/src/types/release.ts)"]
    n1["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n1 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/ProjectReleaseDetailPage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `created_at`, `details`, `from_project_id`, `id`, `kind`, `reason`, `recorded_by_actor_id`, `recorded_by_principal_id`, `source`, `to_project_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProjectReleaseDetailPage` | import | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) | — |
