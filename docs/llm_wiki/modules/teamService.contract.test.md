# teamService.contract.test Module

**Path:** `frontend/src/services/teamService.contract.test.ts`

## Description

_Auto-generated from `frontend/src/services/teamService.contract.test.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/tasks/PersonCapacity` | `PersonCapacity` | — | compiler-dependent |
| `../test/apiContract` | `ContractCall` | Specifier | compiler-dependent |
| `../test/apiContract` | `callFromAxiosArgs`, `contractViolations`, `expectContractCall`, `loadContract` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/team` | `TeamMemberProfileMergePreview` | Declaration | erased |
| `./teamService` | `teamService` | — | compiler-dependent |
| `@testing-library/react` | `fireEvent`, `screen`, `waitFor` | — | compiler-dependent |
| `react` | `createElement` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `contract`, `revisions`, `preview`, `skill`, `profileCases`, `digest`, `member`, `writes` |
| Module calls | `api = hoisted`, `mock`, `contract = loadContract`, `beforeEach`, `describe`, `describe`, `describe`, `digest = repeat`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/PersonCapacity.tsx"]
    n1["frontend/src/services/teamService.contract.test.ts"]
    n2["frontend/src/services/teamService.ts"]
    n3["frontend/src/test/apiContract.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/team.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n2 --> n5
    click n0 "../modules/PersonCapacity.md"
    click n1 "../modules/teamService.contract.test.md"
    click n2 "../modules/teamService.md"
    click n3 "../modules/apiContract.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PersonCapacity](../modules/PersonCapacity.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [apiContract](../modules/apiContract.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_team](../modules/types_team.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Method](../entities/teamService.contract.test_Method.md) | Type alias | 14 | `keyof typeof api` | — |
| [ProfileMethod](../entities/ProfileMethod.md) | Type alias | 34 | <pre><code>&#124; &#39;getProfiles&#39; &#124; &#39;getProfile&#39; &#124; &#39;createProfile&#39; &#124; &#39;updateProfile&#39; &#124; &#39;deleteProfile&#39; &#124; &#39;getProfileMergePreview&#39;&#10;    &#124; &#39;mergeProfile&#39; &#124; &#39;createProfileSkill&#39; &#124; &#39;updateProfileSkill&#39; &#124; &#39;deleteProfileSkill&#39; &#124; &#39;getProfileCapacity&#39;</code></pre> | — |
| [Case](../entities/teamService.contract.test_Case.md) | Type alias | 37 | `{ name: string; send: () => Promise<unknown>; method: string; url: string }` | — |
| [ContextInput](../entities/ContextInput.md) | Type alias | 162 | `'header' \| 'body' \| 'none'` | — |
| [Write](../entities/teamService.contract.test_Write.md) | Type alias | 163 | `{ context: ContextInput; send: () => Promise<unknown> }` | — |
| [ReadMethod](../entities/ReadMethod.md) | Type alias | 164 | <pre><code>&#124; &#39;getAll&#39; &#124; &#39;getByIteration&#39; &#124; &#39;getUniqueEmployees&#39; &#124; &#39;getProfiles&#39; &#124; &#39;getProfile&#39; &#124; &#39;getProfileMergePreview&#39;&#10;    &#124; &#39;getProfileCapacity&#39; &#124; &#39;getWorkload&#39; &#124; &#39;getCapacity&#39; &#124; &#39;previewAgentDeletion&#39; &#124; &#39;previewBindingCleanup&#39;&#10;    &#124; &#39;previewModelCleanup&#39; &#124; &#39;previewCleanup&#39;</code></pre> | — |
| [WriteMethod](../entities/WriteMethod.md) | Type alias | 169 | `Exclude<keyof typeof teamService, ReadMethod \| 'bindProfileKey'>` | — |
