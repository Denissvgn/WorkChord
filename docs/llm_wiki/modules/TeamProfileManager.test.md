# TeamProfileManager.test Module

**Path:** `frontend/src/components/team/TeamProfileManager.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamProfileManager.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/adminSession` | `grantTestAdmin`, `revokeTestAdmin`, `testAdminIdentity` | — | compiler-dependent |
| `../../test/identityFixtures` | `localIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamStatus` | Declaration | erased |
| `../../types/team` | `TeamMemberProfile`, `TeamMemberProfileCreate`, `TeamMemberProfileUpdate` | Declaration | erased |
| `../feedback/ToastProvider` | `ToastProvider` | — | compiler-dependent |
| `./TeamProfileManager` | `TeamProfileManager` | — | compiler-dependent |
| `./directoryModel` | `DirectoryRow` | Specifier | compiler-dependent |
| `./directoryModel` | `buildDirectory`, `indexTeamStatus` | — | compiler-dependent |
| `./roleAssignmentModes` | `ASSIGNMENT_MODES_FOR_ROLE` | — | compiler-dependent |
| `@tanstack/react-query` | `QueryClientProvider` | — | compiler-dependent |
| `@testing-library/react` | `act`, `render`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `node:crypto` | `createHash` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `react-router-dom` | `createMemoryRouter`, `RouterProvider` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `teamServiceMock`, `planningMock`, `agentServiceMock`, `apiMock` |
| Module calls | `teamServiceMock = hoisted`, `planningMock = hoisted`, `agentServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `apiMock = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/feedback/ToastProvider.tsx"]
    n1["frontend/src/components/team/directoryModel.ts"]
    n2["frontend/src/components/team/roleAssignmentModes.ts"]
    n3["frontend/src/components/team/TeamProfileManager.test.tsx"]
    n4["frontend/src/components/team/TeamProfileManager.tsx"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/test/adminSession.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/agent.ts"]
    n10["frontend/src/types/team.ts"]
    n1 --> n9
    n1 --> n10
    n2 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n1
    n4 --> n2
    n4 --> n9
    n4 --> n10
    n6 --> n7
    n8 --> n0
    n8 --> n5
    n8 --> n6
    click n0 "../modules/ToastProvider.md"
    click n1 "../modules/directoryModel.md"
    click n2 "../modules/roleAssignmentModes.md"
    click n3 "../modules/TeamProfileManager.test.md"
    click n4 "../modules/TeamProfileManager.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/adminSession.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_agent.md"
    click n10 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ToastProvider](../modules/ToastProvider.md) |
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [roleAssignmentModes](../modules/roleAssignmentModes.md) |
| Outbound | [TeamProfileManager](../modules/TeamProfileManager.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [adminSession](../modules/adminSession.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_team](../modules/types_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |
