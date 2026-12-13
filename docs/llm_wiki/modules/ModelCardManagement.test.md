# ModelCardManagement.test Module

**Path:** `frontend/src/components/team/ModelCardManagement.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/ModelCardManagement.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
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
| Module calls | `service = hoisted`, `mock`, `beforeEach`, `afterEach`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/components/team/ModelCardManagement.test.tsx"]
    n1["frontend/src/components/team/ModelCardManagement.tsx"]
    n2["frontend/src/test/identityFixtures.ts"]
    n3["frontend/src/test/renderWithProviders.tsx"]
    n4["frontend/src/utils/agentAccess.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    click n0 "../modules/ModelCardManagement.test.md"
    click n1 "../modules/ModelCardManagement.md"
    click n2 "../modules/identityFixtures.md"
    click n3 "../modules/renderWithProviders.md"
    click n4 "../modules/agentAccess.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [ModelCardManagement](../modules/ModelCardManagement.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [agentAccess](../modules/agentAccess.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
