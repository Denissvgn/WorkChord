# TaskList.test Module

**Path:** `frontend/src/components/tasks/TaskList.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskList.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../../test/fixtures/taskDetail` | `taskDetailResponse` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/narrowScreen` | `stubNarrowScreen` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/taskFilterDefaults` | `defaultFilters` | — | compiler-dependent |
| `./TaskFiltersBar` | `TaskFilters` | Declaration | erased |
| `./TaskList` | `SortKey` | Declaration | erased |
| `./TaskList` | `TaskList` | — | compiler-dependent |
| `./useAgentRowFacts` | `REVIEWER_PAGE_SIZE` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react` | `useState` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `taskServiceMock`, `labelServiceMock`, `teamMock`, `INTERACTIVE` |
| Module calls | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `teamMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `describe`, `it`, `it`, `it`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskFiltersBar.tsx"]
    n1["frontend/src/components/tasks/TaskList.test.tsx"]
    n2["frontend/src/components/tasks/TaskList.tsx"]
    n3["frontend/src/components/tasks/useAgentRowFacts.ts"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n6["frontend/src/test/fixtures/taskDetail.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/narrowScreen.ts"]
    n9["frontend/src/test/renderWithProviders.tsx"]
    n10["frontend/src/types/task.ts"]
    n11["frontend/src/utils/taskFilterDefaults.ts"]
    n0 --> n11
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n1 --> n10
    n1 --> n11
    n2 --> n0
    n2 --> n3
    n2 --> n10
    n3 --> n10
    n5 --> n10
    n6 --> n10
    n9 --> n4
    n11 --> n0
    click n0 "../modules/TaskFiltersBar.md"
    click n1 "../modules/TaskList.test.md"
    click n2 "../modules/TaskList.md"
    click n3 "../modules/useAgentRowFacts.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/deliveryEvidence.md"
    click n6 "../modules/taskDetail.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/narrowScreen.md"
    click n9 "../modules/renderWithProviders.md"
    click n10 "../modules/types_task.md"
    click n11 "../modules/taskFilterDefaults.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskFiltersBar](../modules/TaskFiltersBar.md) |
| Outbound | [TaskList](../modules/TaskList.md) |
| Outbound | [useAgentRowFacts](../modules/useAgentRowFacts.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [deliveryEvidence](../modules/deliveryEvidence.md) |
| Outbound | [taskDetail](../modules/taskDetail.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [narrowScreen](../modules/narrowScreen.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [taskFilterDefaults](../modules/taskFilterDefaults.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
