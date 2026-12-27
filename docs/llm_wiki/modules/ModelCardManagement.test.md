# ModelCardManagement.test Module

**Path:** `frontend/src/components/team/ModelCardManagement.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ModelCardManagement.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n` | — | compiler-dependent |
| `../../test/fixtures/agentReasonRefusals.json` | `fixture` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../utils/agentAccess` | `clearAgentApiKey`, `setAgentApiKey` | — | compiler-dependent |
| `./ModelCardManagement` | `ModelCardManagement` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `existing`, `additions`, `review` |
| Module calls | `service = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/ModelCardManagement.test.tsx"]
    n1["frontend/src/components/team/ModelCardManagement.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/utils/agentAccess.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n4 --> n2
    click n0 "../modules/ModelCardManagement.test.md"
    click n1 "../modules/ModelCardManagement.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ModelCardManagement](../modules/ModelCardManagement.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [agentAccess](../modules/agentAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
