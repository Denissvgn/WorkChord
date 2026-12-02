# ReleaseDeploymentHistory Module

**Path:** `frontend/src/components/releases/ReleaseDeploymentHistory.tsx`

## Description

_Auto-generated from `frontend/src/components/releases/ReleaseDeploymentHistory.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/release` | `ReleaseDeployment` | Declaration | erased |
| `../../utils/formatDate` | `formatDateTime` | — | compiler-dependent |
| `../ui/tone` | `pillToneClassName` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ReleaseDeploymentHistory` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/releases/ReleaseDeploymentHistory.tsx"]
    n1["frontend/src/components/ui/tone.ts"]
    n2["frontend/src/pages/ProjectReleaseDetailPage.tsx"]
    n3["frontend/src/types/release.ts"]
    n4["frontend/src/utils/formatDate.ts"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    click n0 "../modules/ReleaseDeploymentHistory.md"
    click n1 "../modules/tone.md"
    click n2 "../modules/ProjectReleaseDetailPage.md"
    click n3 "../modules/types_release.md"
    click n4 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectReleaseDetailPage](../modules/ProjectReleaseDetailPage.md) |
| Outbound | [tone](../modules/tone.md) |
| Outbound | [types_release](../modules/types_release.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ReleaseDeploymentHistory` | `({ deployments }: { deployments: ReleaseDeployment[] })` | — | — |
