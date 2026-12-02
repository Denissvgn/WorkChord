# ProjectReleasesTab.test Module

**Path:** `frontend/src/components/projects/ProjectReleasesTab.test.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/ProjectReleasesTab.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/release` | `Release` | Declaration | erased |
| `./ProjectReleasesTab` | `ProjectReleasesTab` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `it` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/projects/ProjectReleasesTab.test.tsx"]
    n1["frontend/src/components/projects/ProjectReleasesTab.tsx"]
    n2["frontend/src/test/renderWithProviders.tsx"]
    n3["frontend/src/types/release.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n1 --> n3
    click n0 "../modules/ProjectReleasesTab.test.md"
    click n1 "../modules/ProjectReleasesTab.md"
    click n2 "../modules/renderWithProviders.md"
    click n3 "../modules/types_release.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ProjectReleasesTab](../modules/ProjectReleasesTab.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_release](../modules/types_release.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
