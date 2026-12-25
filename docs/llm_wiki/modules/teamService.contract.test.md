# teamService.contract.test Module

**Path:** `frontend/src/services/teamService.contract.test.ts`

## Description

_Auto-generated from `frontend/src/services/teamService.contract.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/tasks/PersonCapacity` | `PersonCapacity` | — | compiler-dependent |
| `../test/apiContract` | `ContractCall`, `RevisionContextPlace` | Specifier | compiler-dependent |
| `../test/apiContract` | `callFromRequestConfig`, `contractRoute`, `contractViolations`, `expectContractCall`, `loadContract`, `revisionContextViolations` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/team` | `TeamMemberProfileMergePreview` | Declaration | erased |
| `./api` | `api` | — | compiler-dependent |
| `./teamService` | `teamService` | — | compiler-dependent |
| `@testing-library/react` | `fireEvent`, `screen`, `waitFor` | — | compiler-dependent |
| `axios` | `InternalAxiosRequestConfig` | Declaration | erased |
| `react` | `createElement` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `contract`, `sent`, `originalAdapter`, `revisionContext`, `revisions`, `preview`, `skill`, `profileCases`, `digest`, `member`, `writes` |
| Module calls | `contract = loadContract`, `beforeEach`, `afterEach`, `describe`, `describe`, `describe`, `describe`, `describe`, `digest = repeat`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/PersonCapacity.tsx"]
    n1["frontend/src/services/api.ts"]
    n2["frontend/src/services/teamService.contract.test.ts"]
    n3["frontend/src/services/teamService.ts"]
    n4["frontend/src/test/apiContract.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/team.ts"]
    n0 --> n1
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n3 --> n1
    n3 --> n6
    click n0 "../modules/PersonCapacity.md"
    click n1 "../modules/api.md"
    click n2 "../modules/teamService.contract.test.md"
    click n3 "../modules/teamService.md"
    click n4 "../modules/apiContract.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PersonCapacity](../modules/PersonCapacity.md) |
| Outbound | [api](../modules/api.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [apiContract](../modules/apiContract.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_team](../modules/types_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ProfileMethod](../entities/ProfileMethod.md) | Type alias | 72 | <pre><code>&#124; &#39;getProfiles&#39; &#124; &#39;getProfile&#39; &#124; &#39;createProfile&#39; &#124; &#39;updateProfile&#39; &#124; &#39;deleteProfile&#39; &#124; &#39;getProfileMergePreview&#39;&#10;    &#124; &#39;mergeProfile&#39; &#124; &#39;createProfileSkill&#39; &#124; &#39;updateProfileSkill&#39; &#124; &#39;deleteProfileSkill&#39; &#124; &#39;getProfileCapacity&#39;</code></pre> | — |
| [Case](../entities/teamService.contract.test_Case.md) | Type alias | 75 | `{ name: string; send: () => Promise<unknown>; method: string; url: string }` | — |
| [ContextInput](../entities/ContextInput.md) | Type alias | 274 | `'header' \| 'body' \| 'none'` | — |
| [Write](../entities/teamService.contract.test_Write.md) | Type alias | 275 | `{ context: ContextInput; send: () => Promise<unknown> }` | — |
| [ReadMethod](../entities/ReadMethod.md) | Type alias | 276 | <pre><code>&#124; &#39;getAll&#39; &#124; &#39;getByIteration&#39; &#124; &#39;getUniqueEmployees&#39; &#124; &#39;getProfiles&#39; &#124; &#39;getProfile&#39; &#124; &#39;getProfileMergePreview&#39;&#10;    &#124; &#39;getProfileCapacity&#39; &#124; &#39;getWorkload&#39; &#124; &#39;getCapacity&#39; &#124; &#39;previewAgentDeletion&#39; &#124; &#39;previewBindingCleanup&#39;&#10;    &#124; &#39;previewModelCleanup&#39; &#124; &#39;previewCleanup&#39;</code></pre> | — |
| [WriteMethod](../entities/WriteMethod.md) | Type alias | 281 | `Exclude<keyof typeof teamService, ReadMethod \| 'bindProfileKey'>` | — |
