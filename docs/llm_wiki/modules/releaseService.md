# releaseService Module

**Path:** `frontend/src/services/releaseService.ts`

## Description

_Auto-generated from `frontend/src/services/releaseService.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/release` | `Release`, `ReleaseArchiveRequest`, `ReleaseCreateRequest`, `ReleaseMoveCheck`, `ReleaseMoveRequest`, `ReleaseUpdateRequest` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `releaseService` |
| Constants | `releaseService` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/releases/ReleaseArchiveForm.tsx"]
    n1["frontend/src/components/releases/ReleaseForm.tsx"]
    n2["frontend/src/components/releases/ReleaseMoveForm.tsx"]
    n3["frontend/src/pages/ProjectDetailPage.tsx"]
    n4["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n5["frontend/src/services/api.ts"]
    n6["frontend/src/services/releaseService.ts"]
    n7["frontend/src/types/release.ts"]
    n0 --> n6
    n0 --> n7
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n2 --> n7
    n3 --> n1
    n3 --> n6
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n4 --> n7
    n6 --> n5
    n6 --> n7
    click n0 "../modules/ReleaseArchiveForm.md"
    click n1 "../modules/ReleaseForm.md"
    click n2 "../modules/ReleaseMoveForm.md"
    click n3 "../modules/ProjectDetailPage.md"
    click n4 "../modules/ProjectReleaseDetailPage.md"
    click n5 "../modules/api.md"
    click n6 "../modules/releaseService.md"
    click n7 "../modules/types_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ReleaseArchiveForm](../modules/ReleaseArchiveForm.md) |
| Inbound | [ReleaseForm](../modules/ReleaseForm.md) |
| Inbound | [ReleaseMoveForm](../modules/ReleaseMoveForm.md) |
| Inbound | [ProjectDetailPage](../modules/ProjectDetailPage.md) |
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [types_release](../modules/types_release.md) |
