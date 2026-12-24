# deliveryLabels.test Module

**Path:** `frontend/src/components/tasks/deliveryLabels.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/deliveryLabels.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/deliveryEvidence` | `deliveryEvidence` | — | compiler-dependent |
| `../../test/fixtures/taskDetail` | `taskDetailResponse` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../gantt/GanttChart` | `GanttChart` | — | compiler-dependent |
| `../projects/ProjectTaskTree` | `ProjectTaskTree` | — | compiler-dependent |
| `./KanbanBoard/KanbanCard` | `KanbanCard` | — | compiler-dependent |
| `./TaskHeldAcceptance` | `TaskHeldAcceptance` | — | compiler-dependent |
| `./TaskList` | `TaskList` | — | compiler-dependent |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./TaskReviewer` | `TaskReviewer` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `tasksApi`, `agent`, `base`, `ROWS`, `LABELS`, `claim`, `retained`, `headChanged`, `STEPS` |
| Module calls | `tasksApi = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/deliveryLabels.test.tsx"]
    n1 --> n0
    click n1 "../modules/deliveryLabels.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (13) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 13 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Step](../entities/Step.md) | Interface | 78 | — | — |
| [Label](../entities/deliveryLabels.test_Label.md) | Type alias | 88 | `'retained' \| 'saved' \| 'working' \| 'implemented' \| 'awaiting' \| 'inReview' \| 'awaitingMerge' \| 'accepted'` | — |
