# AgentModelAdministration.test Module

**Path:** `frontend/src/components/team/AgentModelAdministration.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentModelAdministration.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/adminState` | `isAdminIdentity` | — | compiler-dependent |
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../pages/TeamPage` | `TeamPage` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess` | — | compiler-dependent |
| `../../test/adminSession` | `setTestIdentity`, `testAdminIdentity` | — | compiler-dependent |
| `../../test/fixtures/agentReasonRefusals.json` | `fixture` | — | compiler-dependent |
| `../../test/identityFixtures` | `confirmedLocalIdentity`, `localIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActor`, `AgentActorRosterItem`, `AgentCapabilities`, `AgentModelBinding`, `AgentModelCatalogEntry` | Declaration | erased |
| `../feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `./AgentModelAdministration` | `AgentModelAdministration` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `render`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `react-router-dom` | `createMemoryRouter`, `RouterProvider` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `agentAccessMock`, `adminAccessMock`, `cleanupService`, `agentServiceMock` |
| Module calls | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `cleanupService = hoisted`, `mock`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n1 --> n0
    click n1 "../modules/AgentModelAdministration.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
