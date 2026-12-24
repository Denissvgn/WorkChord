# WorkRefreshStatus.test Module

**Path:** `frontend/src/components/feedback/WorkRefreshStatus.test.tsx`

## Description

_Auto-generated from `frontend/src/components/feedback/WorkRefreshStatus.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Button` | `Button` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `./WorkRefreshStatus` | `WorkRefreshStatus` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor` | — | compiler-dependent |
| `react` | `lazy`, `Suspense`, `useState` | — | compiler-dependent |
| `vitest` | `afterEach`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `afterEach`, `it`, `it`, `it`, `it` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/feedback/WorkRefreshStatus.test.tsx"]
    n2["frontend/src/components/feedback/WorkRefreshStatus.tsx"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n2 --> n0
    click n0 "../modules/Button.md"
    click n1 "../modules/WorkRefreshStatus.test.md"
    click n2 "../modules/WorkRefreshStatus.md"
    click n3 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [Button](../modules/Button.md) |
| Outbound | [WorkRefreshStatus](../modules/WorkRefreshStatus.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |
