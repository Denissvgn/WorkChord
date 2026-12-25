# GanttBarInputs Module

**Path:** `frontend/src/components/gantt/GanttBarInputs.tsx`

## Description

_Auto-generated from `frontend/src/components/gantt/GanttBarInputs.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../components/common/Select` | `Select` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../utils/workNumbers` | `effortDayCount`, `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useEffect`, `useId`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `GanttBarInputChanges`, `GanttBarInputs` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Select.tsx"]
    n2["frontend/src/components/feedback/QueryState.tsx"]
    n3["frontend/src/components/gantt/GanttBarInputs.tsx"]
    n4["frontend/src/components/gantt/GanttChart.tsx"]
    n5["frontend/src/components/tasks/effortDisplay.test.tsx"]
    n6["frontend/src/services/teamService.ts"]
    n7["frontend/src/types/gantt.ts"]
    n8["frontend/src/utils/workNumbers.ts"]
    n2 --> n0
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n7
    n5 --> n3
    n5 --> n7
    click n0 "../modules/Button.md"
    click n1 "../modules/Select.md"
    click n2 "../modules/QueryState.md"
    click n3 "../modules/GanttBarInputs.md"
    click n4 "../modules/GanttChart.md"
    click n5 "../modules/effortDisplay.test.md"
    click n6 "../modules/teamService.md"
    click n7 "../modules/types_gantt.md"
    click n8 "../modules/workNumbers.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [GanttChart](../modules/GanttChart.md) |
| Inbound | [effortDisplay.test](../modules/effortDisplay.test.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Select](../modules/Select.md) |
| Outbound | [QueryState](../modules/QueryState.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [workNumbers](../modules/workNumbers.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [GanttBarInputChanges](../entities/GanttBarInputChanges.md) | Interface | 11 | — | — |
| [GanttBarInputsProps](../entities/GanttBarInputsProps.md) | Interface | 19 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `GanttBarInputs` | `({ task, iterationId, hoursPerDay, taskOptions, anchor, onApply, onMoreFields, onClose }: GanttBarInputsProps)` | — | The five inputs that move a task's dates. Dates themselves are scheduler |
