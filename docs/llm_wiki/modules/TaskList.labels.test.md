# TaskList.labels.test Module

**Path:** `frontend/src/components/tasks/TaskList.labels.test.tsx`

## Description

/** The task list alone: label colours, the order of the answers, and the task read's own failure. */

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/taskLabels.en` | `taskLabelsEnglish` | — | compiler-dependent |
| `../../test/labelLookupFixtures` | `Answer` | Specifier | compiler-dependent |
| `../../test/labelLookupFixtures` | `activeGroups`, `allGroups`, `answering`, `fails`, `held`, `labelledTasks` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/label` | `LabelGroup` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `./TaskList` | `TaskList` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `taskServiceMock`, `labelServiceMock`, `teamServiceMock`, `ALL` |
| Module calls | `taskServiceMock = hoisted`, `labelServiceMock = hoisted`, `teamServiceMock = hoisted`, `mock`, `mock`, `mock`, `mock`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/TaskList.labels.test.tsx"]
    n1["frontend/src/components/tasks/TaskList.tsx"]
    n2["frontend/src/i18n/taskLabels.en.ts"]
    n3["frontend/src/test/labelLookupFixtures.ts"]
    n4["frontend/src/test/renderWithProviders.tsx"]
    n5["frontend/src/types/label.ts"]
    n6["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n1 --> n5
    n1 --> n6
    n3 --> n5
    n3 --> n6
    click n0 "../modules/TaskList.labels.test.md"
    click n1 "../modules/TaskList.md"
    click n2 "../modules/taskLabels.en.md"
    click n3 "../modules/labelLookupFixtures.md"
    click n4 "../modules/renderWithProviders.md"
    click n5 "../modules/types_label.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [TaskList](../modules/TaskList.md) |
| Outbound | [taskLabels.en](../modules/taskLabels.en.md) |
| Outbound | [labelLookupFixtures](../modules/labelLookupFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_label](../modules/types_label.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
