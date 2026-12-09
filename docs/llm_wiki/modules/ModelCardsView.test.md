# ModelCardsView.test Module

**Path:** `frontend/src/components/team/ModelCardsView.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ModelCardsView.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentActorRosterItem`, `AgentModelBinding`, `ModelCard` | Declaration | erased |
| `./ModelCardsView` | `ModelCardsView` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `cards` |
| Module calls | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/ModelCardsView.test.tsx"]
    n1["frontend/src/components/team/ModelCardsView.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/adminAccessMock.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n1 --> n5
    n4 --> n2
    click n0 "../modules/ModelCardsView.test.md"
    click n1 "../modules/ModelCardsView.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/adminAccessMock.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ModelCardsView](../modules/ModelCardsView.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [adminAccessMock](../modules/adminAccessMock.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
