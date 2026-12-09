# AppShell Module

**Path:** `frontend/src/components/layout/AppShell.tsx`

## Description

_Auto-generated from `frontend/src/components/layout/AppShell.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/firstRun/FirstRunLanding` | `FirstRunLanding` | — | compiler-dependent |
| `../../features/identity/IdentityBanners` | `IdentityBanners` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useClaimIdentityBanners` | — | compiler-dependent |
| `../../features/scope/useWorkScope` | `useWorkScope` | — | compiler-dependent |
| `../../store/themeStore` | `useThemeStore` | — | compiler-dependent |
| `../admin/AgentAdminSessionBanner` | `AgentAdminSessionBanner` | — | compiler-dependent |
| `../feedback/WorkRefreshStatus` | `WorkRefreshStatus` | — | compiler-dependent |
| `./AppSidebar` | `AppSidebar` | — | compiler-dependent |
| `./AppTopNav` | `AppTopNav` | — | compiler-dependent |
| `./CommandMenu` | `CommandMenu` | — | compiler-dependent |
| `./DocumentMetadata` | `DocumentMetadata` | — | compiler-dependent |
| `./RouteErrorBoundary` | `RouteErrorBoundary` | — | compiler-dependent |
| `framer-motion` | `MotionConfig` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useEffect`, `useRef` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useLocation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `AppShell` |
| Constants | `SCROLL_LOCK_PATHS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/layout/AppShell.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/AppShell.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `AppShell` | `({ children }: { children: ReactNode })` | — | — |
