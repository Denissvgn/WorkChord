# IdentityChangeRemedy.test Module

**Path:** `frontend/src/components/team/IdentityChangeRemedy.test.tsx`

## Description

_Auto-generated from `frontend/src/components/team/IdentityChangeRemedy.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/StepUpPrompt` | `StepUpPrompt` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../services/api` | `api`, `setSessionIntegrity` | — | compiler-dependent |
| `../../services/stepUp` | `settleStepUp` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamMemberStatus`, `AgentTeamStatus` | Declaration | erased |
| `./IdentityChangeRemedy` | `IdentityChangeRemedy` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor`, `within` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `PREVIOUS`, `CURRENT`, `SETTLE_URL`, `originalAdapter`, `server` |
| Module calls | `server = fn`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/team/IdentityChangeRemedy.test.tsx"]
    n1["frontend/src/components/team/IdentityChangeRemedy.tsx"]
    n2["frontend/src/features/identity/StepUpPrompt.tsx"]
    n3["frontend/src/i18n/i18n.ts"]
    n4["frontend/src/services/api.ts"]
    n5["frontend/src/services/stepUp.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/agent.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n1 --> n5
    n2 --> n5
    n4 --> n5
    n7 --> n3
    click n0 "../modules/IdentityChangeRemedy.test.md"
    click n1 "../modules/IdentityChangeRemedy.md"
    click n2 "../modules/StepUpPrompt.md"
    click n3 "../modules/i18n.md"
    click n4 "../modules/api.md"
    click n5 "../modules/stepUp.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_agent.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [IdentityChangeRemedy](../modules/IdentityChangeRemedy.md) |
| Outbound | [StepUpPrompt](../modules/StepUpPrompt.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [stepUp](../modules/stepUp.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_agent](../modules/types_agent.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
