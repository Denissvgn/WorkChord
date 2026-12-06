# TeamProfileManager.test Module

**Path:** `frontend/src/components/team/TeamProfileManager.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamProfileManager.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamStatus` | Declaration | erased |
| `../../types/team` | `TeamMemberProfile`, `TeamMemberProfileCreate`, `TeamMemberProfileUpdate` | Declaration | erased |
| `../../utils/adminAccess` | `clearAdminApiKey`, `setAdminApiKey` | — | compiler-dependent |
| `../feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `./TeamProfileManager` | `TeamProfileManager` | — | compiler-dependent |
| `./directoryModel` | `DirectoryRow` | Specifier | compiler-dependent |
| `./directoryModel` | `buildDirectory`, `indexTeamStatus` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `render`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `node:crypto` | `createHash` | — | compiler-dependent |
| `react-router-dom` | `createMemoryRouter`, `RouterProvider` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `teamServiceMock`, `planningMock`, `agentServiceMock`, `apiMock` |
| Module calls | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `apiMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/ToastProvider.tsx"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n2["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n3["frontend/src/components/team/TeamProfileManager.tsx"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/agent.ts"]
    n6["frontend/src/types/team.ts"]
    n7["frontend/src/utils/adminAccess.ts"]
    n1 --> n5
    n1 --> n6
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n3 --> n1
    n3 --> n5
    n3 --> n6
    n4 --> n0
    click n0 "../modules/ToastProvider.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/TeamProfileManager.test.md"
    click n3 "../modules/TeamProfileManager.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_agent.md"
    click n6 "../modules/types_team.md"
    click n7 "../modules/adminAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ToastProvider](../modules/ToastProvider.md) |
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [adminAccess](../modules/adminAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |
