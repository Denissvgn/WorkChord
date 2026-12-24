# IdentityProvider.keepRoute.test Module

**Path:** `frontend/src/features/identity/IdentityProvider.keepRoute.test.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/IdentityProvider.keepRoute.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../pages/TeamPage` | `TeamPage` | — | compiler-dependent |
| `../../services/api` | `api`, `setSessionIntegrity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithDataRouter`, `renderWithProviders` | — | compiler-dependent |
| `../../utils/agentAccess` | `clearAgentApiKey`, `hasAgentApiKey`, `setAgentApiKey` | — | compiler-dependent |
| `../firstRun/FirstRunLanding` | `FirstRunLanding` | — | compiler-dependent |
| `../firstRun/GetStartedPanel` | `GetStartedPanel` | — | compiler-dependent |
| `../firstRun/useGetStarted` | `useGetStarted` | — | compiler-dependent |
| `../scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `../scope/useWorkScope` | `useWorkScope` | — | compiler-dependent |
| `./IdentityProvider` | `IdentityProvider` | — | compiler-dependent |
| `./identityContext` | `useIdentity` | — | compiler-dependent |
| `@tanstack/react-query` | `useQueryClient` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `react` | `StrictMode`, `useLayoutEffect` | — | compiler-dependent |
| `react-router-dom` | `Link`, `Route`, `Routes`, `useLocation` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `local`, `originalAdapter`, `rememberedDraft` |
| Module calls | `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/firstRun/FirstRunLanding.tsx"]
    n1["frontend/src/features/firstRun/GetStartedPanel.tsx"]
    n2["frontend/src/features/firstRun/useGetStarted.ts"]
    n3["frontend/src/features/identity/identityContext.ts"]
    n4["frontend/src/features/identity/IdentityProvider.keepRoute.test.tsx"]
    n5["frontend/src/features/identity/IdentityProvider.tsx"]
    n6["frontend/src/features/scope/scopeStore.ts"]
    n7["frontend/src/features/scope/useWorkScope.ts"]
    n8["frontend/src/pages/TeamPage.tsx"]
    n9["frontend/src/services/api.ts"]
    n10["frontend/src/test/renderWithProviders.tsx"]
    n11["frontend/src/utils/agentAccess.ts"]
    n0 --> n3
    n0 --> n6
    n1 --> n3
    n1 --> n7
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n3
    n5 --> n6
    n5 --> n9
    n5 --> n11
    n7 --> n6
    n9 --> n11
    n10 --> n3
    click n0 "../modules/FirstRunLanding.md"
    click n1 "../modules/GetStartedPanel.md"
    click n2 "../modules/useGetStarted.md"
    click n3 "../modules/identityContext.md"
    click n4 "../modules/IdentityProvider.keepRoute.test.md"
    click n5 "../modules/IdentityProvider.md"
    click n6 "../modules/scopeStore.md"
    click n7 "../modules/useWorkScope.md"
    click n8 "../modules/TeamPage.md"
    click n9 "../modules/api.md"
    click n10 "../modules/renderWithProviders.md"
    click n11 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [FirstRunLanding](../modules/FirstRunLanding.md) |
| Outbound | [GetStartedPanel](../modules/GetStartedPanel.md) |
| Outbound | [useGetStarted](../modules/useGetStarted.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [IdentityProvider](../modules/IdentityProvider.md) |
| Outbound | [scopeStore](../modules/scopeStore.md) |
| Outbound | [useWorkScope](../modules/useWorkScope.md) |
| Outbound | [TeamPage](../modules/TeamPage.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [agentAccess](../modules/agentAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 6 | 0 |
