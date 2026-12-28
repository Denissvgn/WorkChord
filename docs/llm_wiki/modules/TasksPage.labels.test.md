# TasksPage.labels.test Module

**Path:** `frontend/src/pages/TasksPage.labels.test.tsx`

## Description

/** Tasks while a label lookup is under way, failed or retried: the rows stay, and only what needs the labels waits. */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../i18n/taskLabels.en` | `taskLabelsEnglish` | — | compiler-dependent |
| `../i18n/taskLabels.ru` | `taskLabelsRussian` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/labelLookupFixtures` | `Answer` | Specifier | compiler-dependent |
| `../test/labelLookupFixtures` | `activeGroups`, `allGroups`, `answering`, `fails`, `held`, `labelledTasks`, `SERVER_WORDS` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/label` | `LabelGroup` | Declaration | erased |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `../types/task` | `Task` | Declaration | erased |
| `./TasksPage` | `TasksPage` | — | compiler-dependent |
| `@tanstack/react-query` | `onlineManager`, `QueryClient` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `useLocation` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `workScopeMock`, `iterationServiceMock`, `taskServiceMock`, `savedViewServiceMock`, `labelServiceMock`, `teamServiceMock`, `projectServiceMock`, `sessionServiceMock`, `areaView`, `en`, `BACKEND`, `LEGACY`, `ALL` |
| Module calls | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `labelServiceMock = hoisted`, `teamServiceMock = hoisted`, `projectServiceMock = hoisted`, `sessionServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/i18n/i18n.ts"]
    n1["frontend/src/i18n/taskLabels.en.ts"]
    n2["frontend/src/i18n/taskLabels.ru.ts"]
    n3["frontend/src/pages/TasksPage.labels.test.tsx"]
    n4["frontend/src/pages/TasksPage.tsx"]
    n5["frontend/src/test/identityFixtures.ts"]
    n6["frontend/src/test/labelLookupFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/label.ts"]
    n9["frontend/src/types/savedView.ts"]
    n10["frontend/src/types/task.ts"]
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n9
    n4 --> n10
    n6 --> n8
    n6 --> n10
    n7 --> n0
    click n0 "../modules/i18n.md"
    click n1 "../modules/taskLabels.en.md"
    click n2 "../modules/taskLabels.ru.md"
    click n3 "../modules/TasksPage.labels.test.md"
    click n4 "../modules/TasksPage.md"
    click n5 "../modules/identityFixtures.md"
    click n6 "../modules/labelLookupFixtures.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_label.md"
    click n9 "../modules/savedView.md"
    click n10 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [taskLabels.en](../modules/taskLabels.en.md) |
| Outbound | [taskLabels.ru](../modules/taskLabels.ru.md) |
| Outbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [labelLookupFixtures](../modules/labelLookupFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |
