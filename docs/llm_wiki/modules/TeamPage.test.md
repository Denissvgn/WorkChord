# TeamPage.test Module

**Path:** `frontend/src/pages/TeamPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TeamPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/team/directoryModel` | `CONTACT_WINDOW_MS` | — | compiler-dependent |
| `../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../test/adminSession` | `grantTestAdmin`, `revokeTestAdmin`, `testAdminIdentity` | — | compiler-dependent |
| `../test/identityFixtures` | `localIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `AgentTeamMemberStatus`, `AgentTeamStatus` | Declaration | erased |
| `../types/team` | `TeamMemberProfile`, `TeamMemberProfileSkill` | Declaration | erased |
| `../utils/agentAccess` | `clearAgentApiKey`, `setAgentApiKey` | — | compiler-dependent |
| `./TeamPage` | `TeamPage` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `services`, `binding`, `PEOPLE`, `RECENT`, `NOT_RECENT`, `NEVER` |
| Module calls | `services = hoisted`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/directoryModel.ts"]
    n1["frontend/src/features/identity/identityService.ts"]
    n2["frontend/src/pages/TeamPage.test.tsx"]
    n3["frontend/src/pages/TeamPage.tsx"]
    n4["frontend/src/test/adminSession.ts"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/pageChrome.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/agent.ts"]
    n9["frontend/src/types/team.ts"]
    n10["frontend/src/utils/agentAccess.ts"]
    n0 --> n8
    n0 --> n9
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n4 --> n1
    n4 --> n5
    n5 --> n1
    n7 --> n1
    n7 --> n4
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/identityService.md"
    click n2 "../modules/TeamPage.test.md"
    click n3 "../modules/TeamPage.md"
    click n4 "../modules/adminSession.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/pageChrome.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_agent.md"
    click n9 "../modules/types_team.md"
    click n10 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [TeamPage](../modules/TeamPage.md) |
| Outbound | [adminSession](../modules/adminSession.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [pageChrome](../modules/pageChrome.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [types_team](../modules/types_team.md) |
| Outbound | [agentAccess](../modules/agentAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
