# Release

**Location:** `frontend/src/types/release.ts:33`
**Kind:** Interface
**Bases:** `WorkMetrics`
**Module:** [types_release](../modules/types_release.md)

## Description

_Auto-generated from `Release` in `frontend/src/types/release.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `project_id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `description` | `string \| null` | No | — | — |
| `status` | `ReleaseStatus` | Yes | — | — |
| `target_date` | `string \| null` | No | — | — |
| `shipped_at` | `string \| null` | No | — | — |
| `version` | `string \| null` | No | — | — |
| `environment` | `string \| null` | No | — | — |
| `task_ids` | `number[]` | Yes | — | — |
| `tasks` | `ReleaseTaskSummary[]` | Yes | — | — |
| `deployments` | `ReleaseDeployment[]` | No | — | — |
| `created_at` | `string` | Yes | — | — |
| `updated_at` | `string` | Yes | — | — |
| `archived_at` | `string \| null` | No | — | — |
| `archive_reason` | `string \| null` | No | — | — |
| `archived_by_principal_id` | `number \| null` | No | — | — |
| `superseded_by_release_id` | `number \| null` | No | — | — |
| `is_eligible` | `boolean` | No | — | — |
| `history` | `ReleaseHistoryEntry[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Release (frontend/src/types/release.ts)"]
    n1["WorkMetrics (frontend/src/types/workMetrics.ts)"]
    n2["frontend/src/components/projects/ProjectReleasesTab.test.tsx"]
    n3["ProjectReleasesTab (frontend/src/components/projects/ProjectReleasesTab.tsx)"]
    n4["ReleaseArchiveForm (frontend/src/components/releases/ReleaseArchiveForm.tsx)"]
    n5["ReleaseForm (frontend/src/components/releases/ReleaseForm.tsx)"]
    n6["ReleaseMoveForm (frontend/src/components/releases/ReleaseMoveForm.tsx)"]
    n7["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n8["frontend/src/services/releaseService.ts"]
    n9["isHistoricalRelease (frontend/src/types/release.ts)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    click n0 "../modules/types_release.md"
    click n1 "../modules/workMetrics.md"
    click n2 "../modules/ProjectReleasesTab.test.md"
    click n3 "../modules/ProjectReleasesTab.md"
    click n4 "../modules/ReleaseArchiveForm.md"
    click n5 "../modules/ReleaseForm.md"
    click n6 "../modules/ReleaseMoveForm.md"
    click n7 "../modules/ProjectReleaseDetailPage.md"
    click n8 "../modules/releaseService.md"
    click n9 "../modules/types_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_release](../modules/types_release.md) | 0 | `archive_reason`, `archived_at`, `archived_by_principal_id`, `created_at`, `deployments`, `description`, `environment`, `history`, `id`, `is_eligible`, `name`, `project_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `WorkMetrics` | [workMetrics](../modules/workMetrics.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ProjectReleasesTab.test` | import | [ProjectReleasesTab.test](../modules/ProjectReleasesTab.test.md) | — |
| `ProjectReleasesTab` | type_reference | [ProjectReleasesTab](../modules/ProjectReleasesTab.md) | — |
| `ReleaseArchiveForm` | type_reference | [ReleaseArchiveForm](../modules/ReleaseArchiveForm.md) | — |
| `ReleaseForm` | type_reference | [ReleaseForm](../modules/ReleaseForm.md) | — |
| `ReleaseMoveForm` | type_reference | [ReleaseMoveForm](../modules/ReleaseMoveForm.md) | — |
| `ProjectReleaseDetailPage` | import | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) | — |
| `releaseService` | import | [releaseService](../modules/releaseService.md) | — |
| `isHistoricalRelease` | type_reference | [types_release](../modules/types_release.md) | — |
