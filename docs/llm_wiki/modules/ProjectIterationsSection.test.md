# ProjectIterationsSection.test Module

**Path:** `frontend/src/components/projects/ProjectIterationsSection.test.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/ProjectIterationsSection.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/iteration` | `Iteration` | Declaration | erased |
| `./ProjectIterationsSection` | `ProjectIterationsSection` | — | compiler-dependent |
| `@testing-library/react` | `screen` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `iteration` |
| Module calls | `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/projects/ProjectIterationsSection.test.tsx"]
    n1["frontend/src/components/projects/ProjectIterationsSection.tsx"]
    n2["frontend/src/test/identityFixtures.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/types/iteration.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n1 --> n4
    click n0 "../modules/ProjectIterationsSection.test.md"
    click n1 "../modules/ProjectIterationsSection.md"
    click n2 "../modules/identityFixtures.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/types_iteration.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ProjectIterationsSection](../modules/ProjectIterationsSection.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
