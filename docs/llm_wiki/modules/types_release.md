# release Module

**Path:** `frontend/src/types/release.ts`

## Description

_Auto-generated from `frontend/src/types/release.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `./task` | `TaskDisplayedState`, `TaskStatus` | Declaration | erased |
| `./workMetrics` | `WorkMetrics` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `Release`, `ReleaseAcceptanceDecision`, `ReleaseArchiveRequest`, `ReleaseCreateRequest`, `ReleaseDeployment`, `ReleaseHistoryEntry`, `ReleaseMoveCheck`, `ReleaseMoveRefusal`, `ReleaseMoveRequest`, `ReleaseStatus`, `ReleaseTaskSummary`, `ReleaseUpdateRequest`, `isHistoricalRelease` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/projects/projectDetailShared.ts"]
    n1["frontend/src/components/projects/ProjectReleasesTab.test.tsx"]
    n2["frontend/src/components/projects/ProjectReleasesTab.tsx"]
    n3["frontend/src/components/releases/ReleaseArchiveForm.tsx"]
    n4["frontend/src/components/releases/ReleaseDeploymentHistory.tsx"]
    n5["frontend/src/components/releases/ReleaseForm.tsx"]
    n6["frontend/src/components/releases/ReleaseMoveForm.tsx"]
    n7["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n8["frontend/src/services/releaseService.ts"]
    n9["frontend/src/types/release.ts"]
    n10["frontend/src/types/task.ts"]
    n11["frontend/src/types/workMetrics.ts"]
    n0 --> n9
    n1 --> n2
    n1 --> n9
    n2 --> n0
    n2 --> n9
    n3 --> n8
    n3 --> n9
    n4 --> n9
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n6 --> n8
    n6 --> n9
    n7 --> n3
    n7 --> n4
    n7 --> n5
    n7 --> n6
    n7 --> n8
    n7 --> n9
    n8 --> n9
    n9 --> n10
    n9 --> n11
    click n0 "../modules/projectDetailShared.md"
    click n1 "../modules/ProjectReleasesTab.test.md"
    click n2 "../modules/ProjectReleasesTab.md"
    click n3 "../modules/ReleaseArchiveForm.md"
    click n4 "../modules/ReleaseDeploymentHistory.md"
    click n5 "../modules/ReleaseForm.md"
    click n6 "../modules/ReleaseMoveForm.md"
    click n7 "../modules/ProjectReleaseDetailPage.md"
    click n8 "../modules/releaseService.md"
    click n9 "../modules/types_release.md"
    click n10 "../modules/types_task.md"
    click n11 "../modules/workMetrics.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [projectDetailShared](../modules/projectDetailShared.md) |
| Inbound | [ProjectReleasesTab.test](../modules/ProjectReleasesTab.test.md) |
| Inbound | [ProjectReleasesTab](../modules/ProjectReleasesTab.md) |
| Inbound | [ReleaseArchiveForm](../modules/ReleaseArchiveForm.md) |
| Inbound | [ReleaseDeploymentHistory](../modules/ReleaseDeploymentHistory.md) |
| Inbound | [ReleaseForm](../modules/ReleaseForm.md) |
| Inbound | [ReleaseMoveForm](../modules/ReleaseMoveForm.md) |
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |
| Inbound | [releaseService](../modules/releaseService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [workMetrics](../modules/workMetrics.md) |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReleaseTaskSummary](../entities/types_release_ReleaseTaskSummary.md) | Interface | 6 | — | — |
| [ReleaseDeployment](../entities/types_release_ReleaseDeployment.md) | Interface | 17 | — | One recorded deployment of a release: safe facts and the digest of its acceptance receipt. |
| [Release](../entities/types_release_Release.md) | Interface | 33 | `WorkMetrics` | — |
| [ReleaseHistoryEntry](../entities/types_release_ReleaseHistoryEntry.md) | Interface | 58 | — | — |
| [ReleaseMoveRequest](../entities/types_release_ReleaseMoveRequest.md) | Interface | 71 | — | — |
| [ReleaseArchiveRequest](../entities/types_release_ReleaseArchiveRequest.md) | Interface | 78 | — | — |
| [ReleaseMoveRefusal](../entities/ReleaseMoveRefusal.md) | Interface | 83 | — | — |
| [ReleaseMoveCheck](../entities/ReleaseMoveCheck.md) | Interface | 89 | — | — |
| [ReleaseCreateRequest](../entities/types_release_ReleaseCreateRequest.md) | Interface | 107 | — | — |
| [ReleaseUpdateRequest](../entities/types_release_ReleaseUpdateRequest.md) | Interface | 118 | — | — |
| [ReleaseStatus](../entities/types_release_ReleaseStatus.md) | Type alias | 4 | `'planned' \| 'building' \| 'shipped' \| 'canceled'` | — |
| [ReleaseAcceptanceDecision](../entities/ReleaseAcceptanceDecision.md) | Type alias | 14 | `'accepted' \| 'blocked' \| 'not_run'` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `isHistoricalRelease` | `(release: Pick<Release, 'status' \| 'archived_at'>)` | — | Canceled and archived releases are history, listed apart from live ones. |
