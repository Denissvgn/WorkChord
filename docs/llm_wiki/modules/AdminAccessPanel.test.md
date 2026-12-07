# AdminAccessPanel.test Module

**Path:** `frontend/src/components/settings/AdminAccessPanel.test.tsx`

## Description

_Auto-generated from `frontend/src/components/settings/AdminAccessPanel.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../services/api` | `api`, `setSessionIntegrity` | — | compiler-dependent |
| `../../services/stepUp` | `currentStepUp`, `settleStepUp` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity`, `localIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `./AdminAccessPanel` | `AdminAccessPanel` | — | compiler-dependent |
| `./protectedQueryKeys` | `protectedQueryKeys` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `originalAdapter`, `server` |
| Module calls | `server = fn`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/settings/AdminAccessPanel.test.tsx"]
    n1["frontend/src/components/settings/AdminAccessPanel.tsx"]
    n2["frontend/src/components/settings/protectedQueryKeys.ts"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/services/api.ts"]
    n5["frontend/src/services/stepUp.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n5
    n4 --> n5
    n7 --> n3
    click n0 "../modules/AdminAccessPanel.test.md"
    click n1 "../modules/AdminAccessPanel.md"
    click n2 "../modules/protectedQueryKeys.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/api.md"
    click n5 "../modules/stepUp.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AdminAccessPanel](../modules/AdminAccessPanel.md) |
| Outbound | [protectedQueryKeys](../modules/protectedQueryKeys.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [stepUp](../modules/stepUp.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
