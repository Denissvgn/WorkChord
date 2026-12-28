# WaitingWorkNotice.test Module

**Path:** `frontend/src/components/tasks/WaitingWorkNotice.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/WaitingWorkNotice.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/ownerApproval` | `approvalWait`, `waitsForGate` | — | compiler-dependent |
| `../../test/fixtures/waitingWork` | `ACTOR`, `NAMES`, `REVIEWER_PROFILE`, `WORKER_PROFILE`, `agentTask`, `assignment`, `defaultMembers`, `rosterActor`, `teamMember`, `teamStatus` | — | compiler-dependent |
| `../../test/identityFixtures` | `confirmedLocalIdentity`, `localIdentity`, `memberIdentity`, `ownerIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders`, `createTestQueryClient` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMemberStatus`, `AgentTeamRole` | Declaration | erased |
| `../team/TeamDirectory` | `TeamDirectory` | — | compiler-dependent |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./WaitingWorkNotice` | `WaitingWorkNotice` | — | compiler-dependent |
| `@tanstack/react-query` | `onlineManager` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `EXPECTED` |
| Module calls | `api = hoisted`, `mock`, `beforeEach`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskReadView.tsx"]
    n1["frontend/src/components/tasks/WaitingWorkNotice.test.tsx"]
    n2["frontend/src/components/tasks/WaitingWorkNotice.tsx"]
    n3["frontend/src/components/team/TeamDirectory.tsx"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/fixtures/ownerApproval.ts"]
    n6["frontend/src/test/fixtures/waitingWork.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/agent.ts"]
    n0 --> n2
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n2 --> n9
    n6 --> n9
    n8 --> n4
    click n0 "../modules/TaskReadView.md"
    click n1 "../modules/WaitingWorkNotice.test.md"
    click n2 "../modules/WaitingWorkNotice.md"
    click n3 "../modules/TeamDirectory.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/fixtures_ownerApproval.md"
    click n6 "../modules/fixtures_waitingWork.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [WaitingWorkNotice](../modules/WaitingWorkNotice.md) |
| Outbound | [TeamDirectory](../modules/TeamDirectory.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) |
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
| [Server](../entities/WaitingWorkNotice.test_Server.md) | Interface | 19 | — | — |
