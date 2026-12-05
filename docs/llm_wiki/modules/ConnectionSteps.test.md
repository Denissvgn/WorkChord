# ConnectionSteps.test Module

**Path:** `frontend/src/components/team/ConnectionSteps.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ConnectionSteps.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/connectAgent` | `handoffModels`, `withIntendedModel` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMaster`, `AgentTeamMemberSpec`, `AgentTeamMemberStatus`, `AgentTeamRuntimeIdentityStatus`, `AgentModelCatalogEntry`, `AgentTeamRuntimeHandoff` | Declaration | erased |
| `../../utils/copyText` | `copyText` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDateTime`, `formatDateTimeWithSeconds` | — | compiler-dependent |
| `./ConnectionSteps` | `ConnectionSteps` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `catalogMock`, `worker`, `manifest` |
| Module calls | `catalogMock = hoisted`, `mock`, `mock`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/ConnectionSteps.test.tsx"]
    n1["frontend/src/components/team/ConnectionSteps.tsx"]
    n2["frontend/src/features/agentTeamSetup/connectAgent.ts"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/agent.ts"]
    n6["frontend/src/utils/copyText.ts"]
    n7["frontend/src/utils/formatDate.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n2
    n1 --> n5
    n1 --> n7
    n2 --> n5
    n4 --> n3
    click n0 "../modules/ConnectionSteps.test.md"
    click n1 "../modules/ConnectionSteps.md"
    click n2 "../modules/connectAgent.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_agent.md"
    click n6 "../modules/copyText.md"
    click n7 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ConnectionSteps](../modules/ConnectionSteps.md) |
| Outbound | [connectAgent](../modules/connectAgent.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |
| Outbound | [copyText](../modules/copyText.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
