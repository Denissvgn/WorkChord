# TeamRequestAdvice.test Module

**Path:** `frontend/src/components/team/TeamRequestAdvice.test.tsx`

## Description

/**
 * What the Team page advises after a refused or failed request has to work for whoever reads it: in a trusted-local
 * workspace and with managed sign-in, without dropping what was typed, and without saying how a change ended when
 * the page does not know.
 */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentTeamSetup/requestFailure` | `describeRequestFailure` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/adminAccessMock` | `adminAccess`, `keylessReader` | — | compiler-dependent |
| `../../test/identityFixtures` | `adminIdentity`, `confirmedLocalIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/agent` | `AgentTeamStatus` | Declaration | erased |
| `./AgentManifestWorkflow` | `AgentManifestWorkflow` | — | compiler-dependent |
| `./AgentTeamRemovalDialog` | `AgentTeamRemovalDialog` | — | compiler-dependent |
| `./AgentTeams` | `AgentTeams` | — | compiler-dependent |
| `./AgentWaitingRemovalDialog` | `AgentWaitingRemovalDialog` | — | compiler-dependent |
| `./IdentityChangeRemedy` | `IdentityChangeRemedy` | — | compiler-dependent |
| `./PMProjectOwnership` | `PMProjectOwnership` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `axios` | `AxiosError` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeAll`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `projects`, `RESTORE`, `NO_SIGN_IN_ADVICE`, `OWN_WORDS`, `saved`, `status`, `owned`, `changedIdentity`, `MODES`, `CASES`, `LOST`, `FAILED_WORDS`, `CHANGES` |
| Module calls | `service = hoisted`, `projects = hoisted`, `mock`, `mock`, `mock`, `beforeAll`, `afterEach`, `describe.each(['en', 'ru'] as const)`, `describe.each(['en', 'ru'] as const)`, `beforeEach`, `CASES = flatMap`, `describe.each(CASES)`, `describe.each(['en', 'ru'] as const)` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/team/TeamRequestAdvice.test.tsx"]
    n1 --> n0
    click n1 "../modules/TeamRequestAdvice.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Language](../entities/TeamRequestAdvice.test_Language.md) | Type alias | 35 | `'en' \| 'ru'` | — |
