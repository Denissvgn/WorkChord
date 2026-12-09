# AgentAdminSession.test Module

**Path:** `frontend/src/components/admin/AgentAdminSession.test.tsx`

## Description

_Auto-generated from `frontend/src/components/admin/AgentAdminSession.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../../hooks/useAdminAccess` | `useAdminAccess`, `useKeylessReader` | — | compiler-dependent |
| `../../i18n/adminView` | `adminViewEnglish`, `adminViewRussian` | — | compiler-dependent |
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/sessionMode` | `setAgentAdminSessionMode` | — | compiler-dependent |
| `../common/ConfirmDialog` | `ConfirmDialog` | — | compiler-dependent |
| `../common/Modal` | `Modal` | — | compiler-dependent |
| `../settings/AdminAccessGate` | `AdminAccessGate` | — | compiler-dependent |
| `../settings/AdminAccessPanel` | `AdminAccessPanel` | — | compiler-dependent |
| `../ui/SlideOverDrawer` | `SlideOverDrawer` | — | compiler-dependent |
| `./AdminLockedSurface` | `AdminLockedSurface` | — | compiler-dependent |
| `./AdminViewIndicator` | `AdminViewIndicator` | — | compiler-dependent |
| `./AgentAdminSessionBanner` | `AgentAdminSessionBanner` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within`, `renderHook` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `EXPIRES_AT`, `agentSession`, `copy` |
| Module calls | `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/admin/AgentAdminSession.test.tsx"]
    n1 --> n0
    click n1 "../modules/AgentAdminSession.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (15) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 15 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
