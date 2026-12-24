# TasksPage.toolbar.test Module

**Path:** `frontend/src/pages/TasksPage.toolbar.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TasksPage.toolbar.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../test/pageChrome` | `expectPageChrome` | — | compiler-dependent |
| `../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../types/label` | `LabelGroup` | Declaration | erased |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `../types/task` | `Task` | Declaration | erased |
| `./TasksPage` | `TasksPage` | — | compiler-dependent |
| `@tailwindcss/node` | `compile`, `optimize` | — | compiler-dependent |
| `@testing-library/react` | `act`, `cleanup`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `node:fs` | `readFileSync` | — | compiler-dependent |
| `node:path` | `resolve` | — | compiler-dependent |
| `react-router-dom` | `useLocation` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `workScopeMock`, `iterationServiceMock`, `taskServiceMock`, `savedViewServiceMock`, `labelServiceMock`, `css`, `ana`, `TASKS`, `anaPlannedView`, `unavailable`, `LAYOUT_PROPERTIES`, `SIDES` |
| Module calls | `workScopeMock = hoisted`, `iterationServiceMock = hoisted`, `taskServiceMock = hoisted`, `savedViewServiceMock = hoisted`, `labelServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `css = readFileSync`, `unavailable = assign`, `describe`, `passStyles = Map`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/i18n/i18n.ts"]
    n1["frontend/src/pages/TasksPage.toolbar.test.tsx"]
    n2["frontend/src/pages/TasksPage.tsx"]
    n3["frontend/src/test/identityFixtures.ts"]
    n4["frontend/src/test/pageChrome.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/label.ts"]
    n7["frontend/src/types/savedView.ts"]
    n8["frontend/src/types/task.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n7
    n2 --> n8
    n5 --> n0
    click n0 "../modules/i18n.md"
    click n1 "../modules/TasksPage.toolbar.test.md"
    click n2 "../modules/TasksPage.md"
    click n3 "../modules/identityFixtures.md"
    click n4 "../modules/pageChrome.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_label.md"
    click n7 "../modules/savedView.md"
    click n8 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [pageChrome](../modules/pageChrome.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |
