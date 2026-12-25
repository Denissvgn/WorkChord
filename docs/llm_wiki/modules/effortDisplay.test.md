# effortDisplay.test Module

**Path:** `frontend/src/components/tasks/effortDisplay.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/effortDisplay.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask`, `ScheduleDecisionExplanation` | Declaration | erased |
| `../../types/project` | `Project`, `ProjectSummary` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../gantt/GanttBarInputs` | `GanttBarInputs` | — | compiler-dependent |
| `../gantt/ScheduleExplanationDetails` | `ScheduleExplanationDetails` | — | compiler-dependent |
| `../projects/ProjectSummaryTab` | `ProjectSummaryTab` | — | compiler-dependent |
| `./PipelineView` | `PipelineView` | — | compiler-dependent |
| `./TaskAssigneeDisplay` | `TaskAssigneeDisplay` | — | compiler-dependent |
| `./TaskRow` | `TaskRow` | — | compiler-dependent |
| `./usePipelineBoard` | `usePipelineBoard` | Declaration | erased |
| `@testing-library/react` | `screen` | — | compiler-dependent |
| `vitest` | `afterEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `mock`, `mock`, `mock`, `afterEach`, `describe.each([
    { language: 'en', half: '0.5d', quarter: '0.25d', third: '1.33d', five: '5d', zero: '0d' },
    { language: 'ru', half: '0,5 д.', quarter: '0,25 д.', third: '1,33 д.', five: '5 д.', zero: '0 д.' },
])`, `describe.each([
    { language: 'en', dayHours: 7.5, typed: '10', hint: '= 1.33 days at 7.5 hours per day' },
    { language: 'ru', dayHours: 7.5, typed: '10', hint: '= 1,33 дн. по 7,5 ч. в день' },
    { language: 'en', dayHours: 8, typed: '2', hint: '= 0.25 days at 8 hours per day' },
    { language: 'ru', dayHours: 8, typed: '2', hint: '= 0,25 дн. по 8 ч. в день' },
    { language: 'ru', dayHours: 8, typed: '0.02', hint: '= <0,01 дн. по 8 ч. в день' },
])` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/effortDisplay.test.tsx"]
    n1 --> n0
    click n1 "../modules/effortDisplay.test.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | `frontend` (12) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.
