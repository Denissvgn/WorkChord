# DefinitionReasonsChip.test Module

**Path:** `frontend/src/components/tasks/DefinitionReasonsChip.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/DefinitionReasonsChip.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/planningMasters/planningTaskIssues` | `hasAgentDefinitionGap`, `taskMatchesPlanningIssue` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../planning/PlanAgentDefinitionSection` | `PlanAgentDefinitionSection` | — | compiler-dependent |
| `./taskRowParts` | `TaskStateChipBadge` | — | compiler-dependent |
| `./taskStateChip` | `definitionReasons`, `taskStateChip` | — | compiler-dependent |
| `@testing-library/react` | `act`, `fireEvent`, `screen` | — | compiler-dependent |
| `@testing-library/user-event` | `userEvent` | — | compiler-dependent |
| `vitest` | `describe`, `expect`, `it` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Module calls | `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanAgentDefinitionSection.tsx"]
    n1["frontend/src/components/tasks/DefinitionReasonsChip.test.tsx"]
    n2["frontend/src/components/tasks/taskRowParts.tsx"]
    n3["frontend/src/components/tasks/taskStateChip.ts"]
    n4["frontend/src/features/planningMasters/planningTaskIssues.ts"]
    n5["frontend/src/test/renderWithProviders.tsx"]
    n6["frontend/src/types/task.ts"]
    n0 --> n3
    n0 --> n4
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n3
    n3 --> n6
    n4 --> n6
    click n0 "../modules/PlanAgentDefinitionSection.md"
    click n1 "../modules/DefinitionReasonsChip.test.md"
    click n2 "../modules/taskRowParts.md"
    click n3 "../modules/taskStateChip.md"
    click n4 "../modules/planningTaskIssues.md"
    click n5 "../modules/renderWithProviders.md"
    click n6 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PlanAgentDefinitionSection](../modules/PlanAgentDefinitionSection.md) |
| Outbound | [taskRowParts](../modules/taskRowParts.md) |
| Outbound | [taskStateChip](../modules/taskStateChip.md) |
| Outbound | [planningTaskIssues](../modules/planningTaskIssues.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |
