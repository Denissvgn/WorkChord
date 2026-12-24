# FirstRunLanding.test Module

**Path:** `frontend/src/features/firstRun/FirstRunLanding.test.tsx`

## Description

_Auto-generated from `frontend/src/features/firstRun/FirstRunLanding.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/project` | `Project` | Declaration | erased |
| `../scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `./FirstRunLanding` | `FirstRunLanding` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `react` | `useEffect` | — | compiler-dependent |
| `react-router-dom` | `useLocation`, `useNavigate` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `projects` |
| Module calls | `projects = hoisted`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/features/firstRun/FirstRunLanding.test.tsx"]
    n1["frontend/src/features/firstRun/FirstRunLanding.tsx"]
    n2["frontend/src/features/scope/scopeStore.ts"]
    n3["frontend/src/services/projectService.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/project.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n1 --> n2
    n1 --> n3
    n3 --> n5
    click n0 "../modules/FirstRunLanding.test.md"
    click n1 "../modules/FirstRunLanding.md"
    click n2 "../modules/scopeStore.md"
    click n3 "../modules/projectService.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_project.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [FirstRunLanding](../modules/FirstRunLanding.md) |
| Outbound | [scopeStore](../modules/scopeStore.md) |
| Outbound | [projectService](../modules/projectService.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_project](../modules/types_project.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |
