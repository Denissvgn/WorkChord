# ProjectReleasesTab Module

**Path:** `frontend/src/components/projects/ProjectReleasesTab.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/ProjectReleasesTab.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../types/release` | `Release` | Declaration | erased |
| `../../types/release` | `isHistoricalRelease` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../ui` | `SectionCard` | — | compiler-dependent |
| `./projectDetailShared` | `releaseBadgeClassName`, `releaseStatusLabelKeys`, `t` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Package`, `Plus` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ProjectReleasesTab` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/projects/projectDetailShared.ts"]
    n3["frontend/src/components/projects/ProjectReleasesTab.test.tsx"]
    n4["frontend/src/components/projects/ProjectReleasesTab.tsx"]
    n5["frontend/src/components/ui/index.ts"]
    n6["frontend/src/features/identity/useReadOnly.ts"]
    n7["frontend/src/pages/ProjectDetailPage.tsx"]
    n8["frontend/src/types/release.ts"]
    n9["frontend/src/utils/formatDate.ts"]
    n2 --> n8
    n3 --> n4
    n3 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n8
    n4 --> n9
    n7 --> n0
    n7 --> n1
    n7 --> n2
    n7 --> n4
    n7 --> n5
    n7 --> n6
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/projectDetailShared.md"
    click n3 "../modules/ProjectReleasesTab.test.md"
    click n4 "../modules/ProjectReleasesTab.md"
    click n5 "../modules/index.md"
    click n6 "../modules/useReadOnly.md"
    click n7 "../modules/ProjectDetailPage.md"
    click n8 "../modules/types_release.md"
    click n9 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [ProjectReleasesTab.test](../modules/ProjectReleasesTab.test.md) |
| Inbound | [ProjectDetailPage](../modules/ProjectDetailPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [projectDetailShared](../modules/projectDetailShared.md) |
| Outbound | [index](../modules/index.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [types_release](../modules/types_release.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `ProjectReleasesTab` | <pre><code>&#40;&#123;&#10;    releases&#44;&#10;    isLoading&#44;&#10;    onCreate&#44;&#10;&#125;&#58; &#123;&#10;    releases&#58; Release&#91;&#93;&#59;&#10;    isLoading&#58; boolean&#59;&#10;    onCreate&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | — |
