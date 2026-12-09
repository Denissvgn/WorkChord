# TeamPage.test Module

**Path:** `frontend/src/pages/TeamPage.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TeamPage.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/team/directoryModel` | `CONTACT_WINDOW_MS` | — | compiler-dependent |
| `../features/identity/identityService` | `identityService` | — | compiler-dependent |
| `../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../test/adminSession` | `grantTestAdmin`, `revokeTestAdmin`, `testAdminIdentity` | — | compiler-dependent |
| `../test/identityFixtures` | `localIdentity`, `memberIdentity` | — | compiler-dependent |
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
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/pages/TeamPage.test.tsx"]
    n4["frontend/src/pages/TeamPage.tsx"]
    n5["frontend/src/test/adminSession.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/pageChrome.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/agent.ts"]
    n10["frontend/src/types/team.ts"]
    n11["frontend/src/utils/agentAccess.ts"]
    n0 --> n9
    n0 --> n10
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
    n3 --> n11
    n5 --> n1
    n5 --> n6
    n6 --> n1
    n8 --> n1
    n8 --> n2
    n8 --> n5
    click n0 "../modules/directoryModel.md"
    click n1 "../modules/identityService.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/TeamPage.test.md"
    click n4 "../modules/TeamPage.md"
    click n5 "../modules/adminSession.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/pageChrome.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_agent.md"
    click n10 "../modules/types_team.md"
    click n11 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [directoryModel](../modules/directoryModel.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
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
