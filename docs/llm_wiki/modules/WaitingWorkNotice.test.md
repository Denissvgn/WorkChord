# WaitingWorkNotice.test Module

**Path:** `frontend/src/components/tasks/WaitingWorkNotice.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/WaitingWorkNotice.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/waitingWork` | `ACTOR`, `NAMES`, `REVIEWER_PROFILE`, `WORKER_PROFILE`, `agentTask`, `assignment`, `defaultMembers`, `rosterActor`, `teamMember`, `teamStatus` | — | compiler-dependent |
| `../../test/identityFixtures` | `confirmedLocalIdentity`, `localIdentity`, `memberIdentity`, `ownerIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders`, `createTestQueryClient` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMemberStatus`, `AgentTeamRole` | Declaration | erased |
| `../team/TeamDirectory` | `TeamDirectory` | — | compiler-dependent |
| `./WaitingWorkNotice` | `WaitingWorkNotice` | — | compiler-dependent |
| `@tanstack/react-query` | `onlineManager` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `EXPECTED` |
| Module calls | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n2["frontend/src/components/team/TeamDirectory.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/fixtures/waitingWork.ts"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/renderWithProviders.tsx"]
    n7["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n7
    n4 --> n7
    n6 --> n3
    click n0 "../modules/WaitingWorkNotice.test.md"
    click n1 "../modules/WaitingWorkNotice.md"
    click n2 "../modules/TeamDirectory.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/fixtures_waitingWork.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/renderWithProviders.md"
    click n7 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) |
| Outbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [fixtures_waitingWork](../modules/fixtures_waitingWork.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Server](../entities/WaitingWorkNotice.test_Server.md) | Interface | 17 | — | — |
