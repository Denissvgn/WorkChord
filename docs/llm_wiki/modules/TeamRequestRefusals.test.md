# TeamRequestRefusals.test Module

**Path:** `frontend/src/components/team/TeamRequestRefusals.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/TeamRequestRefusals.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess`, `keylessReader` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamStatus` | Declaration | erased |
| `./AgentTeamRemovalDialog` | `AgentTeamRemovalDialog` | — | compiler-dependent |
| `./AgentTeams` | `AgentTeams` | — | compiler-dependent |
| `./AgentWaitingRemovalDialog` | `AgentWaitingRemovalDialog` | — | compiler-dependent |
| `./PMProjectOwnership` | `PMProjectOwnership` | — | compiler-dependent |
| `./TeamConnect` | `TeamConnect` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `projects` |
| Module calls | `service = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe.each(['en', 'ru'] as const)` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/AgentTeamRemovalDialog.tsx"]
    n1["frontend/src/components/team/AgentTeams.tsx"]
    n2["frontend/src/components/team/AgentWaitingRemovalDialog.tsx"]
    n3["frontend/src/components/team/PMProjectOwnership.tsx"]
    n4["frontend/src/components/team/TeamConnect.tsx"]
    n5["frontend/src/components/team/TeamRequestRefusals.test.tsx"]
    n6["frontend/src/i18n/i18n.ts"]
    n7["frontend/src/test/adminAccessMock.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/agent.ts"]
    n1 --> n9
    n2 --> n0
    n2 --> n9
    n3 --> n9
    n4 --> n9
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n8 --> n6
    click n0 "../modules/AgentTeamRemovalDialog.md"
    click n1 "../modules/AgentTeams.md"
    click n2 "../modules/AgentWaitingRemovalDialog.md"
    click n3 "../modules/PMProjectOwnership.md"
    click n4 "../modules/TeamConnect.md"
    click n5 "../modules/TeamRequestRefusals.test.md"
    click n6 "../modules/i18n.md"
    click n7 "../modules/adminAccessMock.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [AgentTeamRemovalDialog](../modules/AgentTeamRemovalDialog.md) |
| Outbound | [AgentTeams](../modules/AgentTeams.md) |
| Outbound | [AgentWaitingRemovalDialog](../modules/AgentWaitingRemovalDialog.md) |
| Outbound | [PMProjectOwnership](../modules/PMProjectOwnership.md) |
| Outbound | [TeamConnect](../modules/TeamConnect.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [adminAccessMock](../modules/adminAccessMock.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
