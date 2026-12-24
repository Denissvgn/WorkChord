# FirstRunLanding Module

**Path:** `frontend/src/features/firstRun/FirstRunLanding.tsx`

## Description

_Auto-generated from `frontend/src/features/firstRun/FirstRunLanding.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/layout/setupGuideEvents` | `OPEN_SETUP_GUIDE_EVENT` | — | compiler-dependent |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `./getStartedVisibility` | `useGetStartedVisibility` | — | compiler-dependent |
| `./setupReturn` | `useSetupReturn` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useCallback`, `useEffect`, `useRef` | — | compiler-dependent |
| `react-router-dom` | `useLocation`, `useNavigate`, `useNavigationType` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `FirstRunLanding` |
| Constants | `OVERVIEW_PATH`, `EMPTY_WORKSPACE_PATHS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/layout/AppShell.tsx"]
    n1["frontend/src/components/layout/setupGuideEvents.ts"]
    n2["frontend/src/features/firstRun/FirstRunLanding.test.tsx"]
    n3["frontend/src/features/firstRun/FirstRunLanding.tsx"]
    n4["frontend/src/features/firstRun/GetStartedFlow.test.tsx"]
    n5["frontend/src/features/firstRun/GetStartedPanel.test.tsx"]
    n6["frontend/src/features/firstRun/getStartedVisibility.ts"]
    n7["frontend/src/features/firstRun/setupReturn.ts"]
    n8["frontend/src/features/identity/identityContext.ts"]
    n9["frontend/src/features/identity/IdentityProvider.keepRoute.test.tsx"]
    n10["frontend/src/features/scope/scopeStore.ts"]
    n11["frontend/src/services/projectService.ts"]
    n0 --> n3
    n0 --> n8
    n2 --> n3
    n2 --> n10
    n2 --> n11
    n3 --> n1
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n10
    n3 --> n11
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n10
    n5 --> n3
    n5 --> n6
    n5 --> n8
    n5 --> n10
    n9 --> n3
    n9 --> n8
    n9 --> n10
    click n0 "../modules/AppShell.md"
    click n1 "../modules/setupGuideEvents.md"
    click n2 "../modules/FirstRunLanding.test.md"
    click n3 "../modules/FirstRunLanding.md"
    click n4 "../modules/GetStartedFlow.test.md"
    click n5 "../modules/GetStartedPanel.test.md"
    click n6 "../modules/getStartedVisibility.md"
    click n7 "../modules/setupReturn.md"
    click n8 "../modules/identityContext.md"
    click n9 "../modules/IdentityProvider.keepRoute.test.md"
    click n10 "../modules/scopeStore.md"
    click n11 "../modules/projectService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [AppShell](../modules/AppShell.md) |
| Inbound | [FirstRunLanding.test](../modules/FirstRunLanding.test.md) |
| Inbound | [GetStartedFlow.test](../modules/GetStartedFlow.test.md) |
| Inbound | [GetStartedPanel.test](../modules/GetStartedPanel.test.md) |
| Inbound | [IdentityProvider.keepRoute.test](../modules/IdentityProvider.keepRoute.test.md) |
| Outbound | [setupGuideEvents](../modules/setupGuideEvents.md) |
| Outbound | [getStartedVisibility](../modules/getStartedVisibility.md) |
| Outbound | [setupReturn](../modules/setupReturn.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [scopeStore](../modules/scopeStore.md) |
| Outbound | [projectService](../modules/projectService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `FirstRunLanding` | `()` | — | Two ways into the Get started panel on Overview. A workspace with no project opens on |
