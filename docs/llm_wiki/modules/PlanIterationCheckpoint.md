# PlanIterationCheckpoint Module

**Path:** `frontend/src/components/planning/PlanIterationCheckpoint.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/PlanIterationCheckpoint.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/planningMasters/useIterationPanels` | `useIterationPanels` | — | compiler-dependent |
| `../../features/planningMasters/usePlanningNavigationSummary` | `planningNavigationSummaryKey` | — | compiler-dependent |
| `../../services/calendarService` | `calendarService` | — | compiler-dependent |
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/iteration` | `Iteration`, `IterationClosure`, `IterationPlanningReadinessSummary` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `PlanIterationCheckpoint` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/planning/PlanIterationCheckpoint.tsx"]
    n2["frontend/src/features/planningMasters/useIterationPanels.ts"]
    n3["frontend/src/features/planningMasters/usePlanningNavigationSummary.ts"]
    n4["frontend/src/pages/PlanPage.tsx"]
    n5["frontend/src/services/calendarService.ts"]
    n6["frontend/src/services/iterationService.ts"]
    n7["frontend/src/types/iteration.ts"]
    n8["frontend/src/utils/apiError.ts"]
    n9["frontend/src/utils/formatDate.ts"]
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n1 --> n9
    n3 --> n6
    n3 --> n7
    n4 --> n0
    n4 --> n1
    n4 --> n3
    n4 --> n7
    n4 --> n9
    n6 --> n7
    click n0 "../modules/Button.md"
    click n1 "../modules/PlanIterationCheckpoint.md"
    click n2 "../modules/useIterationPanels.md"
    click n3 "../modules/usePlanningNavigationSummary.md"
    click n4 "../modules/PlanPage.md"
    click n5 "../modules/calendarService.md"
    click n6 "../modules/iterationService.md"
    click n7 "../modules/types_iteration.md"
    click n8 "../modules/apiError.md"
    click n9 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanPage](../modules/PlanPage.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [useIterationPanels](../modules/useIterationPanels.md) |
| Outbound | [usePlanningNavigationSummary](../modules/usePlanningNavigationSummary.md) |
| Outbound | [calendarService](../modules/calendarService.md) |
| Outbound | [iterationService](../modules/iterationService.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |
| Outbound | [apiError](../modules/apiError.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanIterationCheckpoint` | `({ iteration, closure, done, calendarOutsideYear = false, readinessCalendarName }: { iteration: Iteration \| null; closure?: IterationClosure; done: boolean; calendarOutsideYear?: boolean; readinessCalendarName?: string \| null })` | — | The body of the Iteration checkpoint: what the iteration in scope is, and the actions that manage |
