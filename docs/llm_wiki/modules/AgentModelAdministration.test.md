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
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../pages/TeamPage` | `TeamPage` | — | compiler-dependent |
| `../../test/adminSession` | `setTestIdentity`, `testAdminIdentity` | — | compiler-dependent |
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
| Constants | `agentAccessMock`, `adminAccessMock`, `agentServiceMock` |
| Module calls | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/ToastProvider.tsx"]
    n1["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n2["frontend/src/components/team/AgentModelAdministration.tsx"]
    n3["frontend/src/features/identity/adminState.ts"]
    n4["frontend/src/features/identity/identityContext.ts"]
    n5["frontend/src/features/identity/identityService.ts"]
    n6["frontend/src/i18n/i18n.ts"]
    n7["frontend/src/pages/TeamPage.tsx"]
    n8["frontend/src/test/adminSession.ts"]
    n9["frontend/src/test/identityFixtures.ts"]
    n10["frontend/src/test/renderWithProviders.tsx"]
    n11["frontend/src/types/agent.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n1 --> n11
    n2 --> n11
    n3 --> n5
    n4 --> n5
    n7 --> n2
    n8 --> n5
    n8 --> n9
    n9 --> n5
    n10 --> n0
    n10 --> n4
    n10 --> n5
    n10 --> n6
    n10 --> n8
    click n0 "../modules/ToastProvider.md"
    click n1 "../modules/AgentModelAdministration.test.md"
    click n2 "../modules/AgentModelAdministration.md"
    click n3 "../modules/adminState.md"
    click n4 "../modules/identityContext.md"
    click n5 "../modules/identityService.md"
    click n6 "../modules/i18n.md"
    click n7 "../modules/TeamPage.md"
    click n8 "../modules/adminSession.md"
    click n9 "../modules/identityFixtures.md"
    click n10 "../modules/renderWithProviders.md"
    click n11 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ToastProvider](../modules/ToastProvider.md) |
| Outbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Outbound | [adminState](../modules/adminState.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [TeamPage](../modules/TeamPage.md) |
| Outbound | [adminSession](../modules/adminSession.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |
