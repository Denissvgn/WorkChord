# AgentModelAdministration.test Module

**Path:** `frontend/src/components/team/AgentModelAdministration.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/AgentModelAdministration.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../pages/TeamPage` | `TeamPage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActor`, `AgentActorRosterItem`, `AgentCapabilities`, `AgentModelBinding`, `AgentModelCatalogEntry` | Declaration | erased |
| `../../utils/adminAccess` | `ADMIN_API_KEY_CHANGED_EVENT`, `hasAdminApiKey` | — | compiler-dependent |
| `../feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `./AgentModelAdministration` | `AgentModelAdministration` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `render`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `react` | `useEffect`, `useReducer` | — | compiler-dependent |
| `react-router-dom` | `createMemoryRouter`, `RouterProvider` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `agentAccessMock`, `adminAccessMock`, `agentServiceMock` |
| Module calls | `agentAccessMock = hoisted`, `adminAccessMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/ToastProvider.tsx"]
    n1["frontend/src/components/team/AgentModelAdministration.test.tsx"]
    n2["frontend/src/components/team/AgentModelAdministration.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/pages/TeamPage.tsx"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/agent.ts"]
    n7["frontend/src/utils/adminAccess.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n6
    n4 --> n2
    n5 --> n0
    n5 --> n3
    click n0 "../modules/ToastProvider.md"
    click n1 "../modules/AgentModelAdministration.test.md"
    click n2 "../modules/AgentModelAdministration.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/TeamPage.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_agent.md"
    click n7 "../modules/adminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ToastProvider](../modules/ToastProvider.md) |
| Outbound | [AgentModelAdministration](../modules/AgentModelAdministration.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [TeamPage](../modules/TeamPage.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [adminAccess](../modules/adminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 6 | 0 |
