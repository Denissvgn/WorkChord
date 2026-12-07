# StepUpPrompt.test Module

**Path:** `frontend/src/features/identity/StepUpPrompt.test.tsx`

## Description

_Auto-generated from `frontend/src/features/identity/StepUpPrompt.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../services/api` | `api`, `setSessionIntegrity` | — | compiler-dependent |
| `../../services/stepUp` | `requestStepUp`, `settleStepUp` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `localIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `./StepUpPrompt` | `StepUpPrompt` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor` | — | compiler-dependent |
| `axios` | `AxiosResponse`, `InternalAxiosRequestConfig` | Declaration | erased |
| `axios` | `AxiosError` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `originalAdapter`, `server` |
| Module calls | `server = fn`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["frontend/src/features/identity/StepUpPrompt.test.tsx"]
    n1["frontend/src/features/identity/StepUpPrompt.tsx"]
    n2["frontend/src/i18n/i18n.ts"]
    n3["frontend/src/services/api.ts"]
    n4["frontend/src/services/stepUp.ts"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/renderWithProviders.tsx"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n4
    n3 --> n4
    n6 --> n2
    click n0 "../modules/StepUpPrompt.test.md"
    click n1 "../modules/StepUpPrompt.md"
    click n2 "../modules/i18n.md"
    click n3 "../modules/api.md"
    click n4 "../modules/stepUp.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/renderWithProviders.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [StepUpPrompt](../modules/StepUpPrompt.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [stepUp](../modules/stepUp.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |
