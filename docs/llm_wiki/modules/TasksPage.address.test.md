# TasksPage.address.test Module

**Path:** `frontend/src/pages/TasksPage.address.test.tsx`

## Description

_Auto-generated from `frontend/src/pages/TasksPage.address.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../components/layout/CommandMenu` | `CommandMenu` | — | compiler-dependent |
| `../components/layout/ScopeBar` | `ScopeBar` | — | compiler-dependent |
| `../components/layout/commandMenuEvents` | `OPEN_COMMAND_MENU_EVENT` | — | compiler-dependent |
| `../features/scope/scopeStore` | `useScopeStore` | — | compiler-dependent |
| `../test/adminAccessMock` | `adminAccess`, `keylessReader` | — | compiler-dependent |
| `../test/renderWithProviders` | `createTestQueryClient`, `renderWithDataRouter` | — | compiler-dependent |
| `../types/savedView` | `SavedView` | Declaration | erased |
| `../types/task` | `Task` | Declaration | erased |
| `./TasksPage` | `TasksPage` | — | compiler-dependent |
| `@tanstack/react-query` | `notifyManager` | — | compiler-dependent |
| `@testing-library/react` | `cleanup`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `Route`, `Routes` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 20; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api`, `tasksApi`, `ana`, `TASKS`, `ITERATIONS`, `VIEW`, `actEnvironment`, `shell`, `app`, `ANSWERS`, `ORDERS`, `TIMINGS`, `SCOPED`, `ELSEWHERE`, `SECOND`, `FILTER_PARAMS`, `CONTROLS`, `BOTH_FILTERS`, `ONE_TIME`, `WRITTEN`, `COMMAND_NAMES`, `KEYS`, `foundBySearch`, `COMMANDS`, `PAGE_CHANGES`, `COMMAND_CASES` |
| Module calls | `api = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `frames = Map`, `beforeEach`, `afterEach`, `ORDERS = flatMap`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `describe`, `KEYS = filter`, `COMMAND_CASES = flatMap`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/layout/CommandMenu.tsx"]
    n1["frontend/src/components/layout/commandMenuEvents.ts"]
    n2["frontend/src/components/layout/ScopeBar.tsx"]
    n3["frontend/src/features/scope/scopeStore.ts"]
    n4["frontend/src/pages/TasksPage.address.test.tsx"]
    n5["frontend/src/pages/TasksPage.tsx"]
    n6["frontend/src/test/adminAccessMock.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/savedView.ts"]
    n9["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n5 --> n8
    n5 --> n9
    click n0 "../modules/CommandMenu.md"
    click n1 "../modules/commandMenuEvents.md"
    click n2 "../modules/ScopeBar.md"
    click n3 "../modules/scopeStore.md"
    click n4 "../modules/TasksPage.address.test.md"
    click n5 "../modules/TasksPage.md"
    click n6 "../modules/adminAccessMock.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/savedView.md"
    click n9 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [CommandMenu](../modules/CommandMenu.md) |
| Outbound | [commandMenuEvents](../modules/commandMenuEvents.md) |
| Outbound | [ScopeBar](../modules/ScopeBar.md) |
| Outbound | [scopeStore](../modules/scopeStore.md) |
| Outbound | [TasksPage](../modules/TasksPage.md) |
| Outbound | [adminAccessMock](../modules/adminAccessMock.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [savedView](../modules/savedView.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 4 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Control](../entities/Control.md) | Interface | 548 | — | — |
| [Command](../entities/TasksPage.address.test_Command.md) | Interface | 850 | — | — |
| [Router](../entities/Router.md) | Type alias | 145 | `ReturnType<typeof renderTasks>['router']` | — |
| [Answer](../entities/TasksPage.address.test_Answer.md) | Type alias | 155 | `typeof ANSWERS[number]` | — |
| [CommandName](../entities/CommandName.md) | Type alias | 864 | `keyof typeof WRITTEN` | — |
