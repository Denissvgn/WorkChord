# PlanIterationCheckpoint Module

**Path:** `frontend/src/components/planning/PlanIterationCheckpoint.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/PlanIterationCheckpoint.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../features/planningMasters/useIterationPanels` | `useIterationPanels` | — | compiler-dependent |
| `../../features/planningMasters/usePlanningNavigationSummary` | `planningNavigationSummaryKey` | — | compiler-dependent |
| `../../services/calendarService` | `calendarService` | — | compiler-dependent |
| `../../services/iterationService` | `iterationService` | — | compiler-dependent |
| `../../types/iteration` | `Iteration`, `IterationClosure`, `IterationPlanningReadinessSummary` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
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
    n0["frontend"]
    n1["frontend/src/components/planning/PlanIterationCheckpoint.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/PlanIterationCheckpoint.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (1) |
| Outbound | `frontend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `PlanIterationCheckpoint` | `({ iteration, closure, done, calendarOutsideYear = false, readinessCalendarName }: { iteration: Iteration \| null; closure?: IterationClosure; done: boolean; calendarOutsideYear?: boolean; readinessCalendarName?: string \| null })` | — | The body of the Iteration checkpoint: what the iteration in scope is, and the actions that manage |
