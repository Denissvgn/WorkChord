# SetDatesPopover Module

**Path:** `frontend/src/components/projects/SetDatesPopover.tsx`

## Description

_Auto-generated from `frontend/src/components/projects/SetDatesPopover.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Specifier | compiler-dependent |
| `../../features/mutationFeedback` | `feedbackMessage` | — | compiler-dependent |
| `../../services/planningInputService` | `ObservedPlanningInput` | Declaration | erased |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `../../types/project` | `Project` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiErrorStatus` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../planning/PlanningInputBoundary` | `PlanningInputBoundary` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQueryClient` | — | compiler-dependent |
| `date-fns` | `addDays`, `format` | — | compiler-dependent |
| `lucide-react` | `CalendarDays` | — | compiler-dependent |
| `react` | `ReactNode` | Declaration | erased |
| `react` | `useCallback`, `useEffect`, `useId`, `useLayoutEffect`, `useRef`, `useState` | — | compiler-dependent |
| `react-dom` | `createPortal` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `SetDatesPopover` |
| Constants | `PANEL_WIDTH`, `GAP`, `EDGE`, `DEFAULT_SPAN_DAYS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/DisabledControl.tsx"]
    n2["frontend/src/components/planning/PlanningInputBoundary.tsx"]
    n3["frontend/src/components/projects/RoadmapView.tsx"]
    n4["frontend/src/components/projects/SetDatesPopover.tsx"]
    n5["frontend/src/features/mutationFeedback.ts"]
    n6["frontend/src/services/planningInputService.ts"]
    n7["frontend/src/services/projectService.ts"]
    n8["frontend/src/types/project.ts"]
    n9["frontend/src/utils/apiError.ts"]
    n2 --> n0
    n2 --> n6
    n3 --> n0
    n3 --> n1
    n3 --> n4
    n3 --> n7
    n3 --> n8
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n7 --> n6
    n7 --> n8
    click n0 "../modules/Button.md"
    click n1 "../modules/DisabledControl.md"
    click n2 "../modules/PlanningInputBoundary.md"
    click n3 "../modules/RoadmapView.md"
    click n4 "../modules/SetDatesPopover.md"
    click n5 "../modules/mutationFeedback.md"
    click n6 "../modules/planningInputService.md"
    click n7 "../modules/projectService.md"
    click n8 "../modules/types_project.md"
    click n9 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [RoadmapView](../modules/RoadmapView.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [DisabledControl](../modules/DisabledControl.md) |
| Outbound | [PlanningInputBoundary](../modules/PlanningInputBoundary.md) |
| Outbound | [mutationFeedback](../modules/mutationFeedback.md) |
| Outbound | [planningInputService](../modules/planningInputService.md) |
| Outbound | [projectService](../modules/projectService.md) |
| Outbound | [types_project](../modules/types_project.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 6 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ProposedDates](../entities/ProposedDates.md) | Type alias | 26 | `{ start: string; target: string }` | Dates to start from instead of today and four weeks on, as `yyyy-MM-dd`. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `SetDatesPopover` | <pre><code>&#40;&#123; project&#44; proposed&#44; readOnlyReason &#125;&#58; &#123;&#10;    project&#58; Project&#59;&#10;    proposed&#63;&#58; ProposedDates&#59;&#10;    &#47;&#42;&#42; Why this session may change no dates &#40;a read&#45;only session&#41;&#59; the trigger is off and says it&#46; &#42;&#47;&#10;    readOnlyReason&#63;&#58; string &#124; null&#59;&#10;&#125;&#41;</code></pre> | — | "Set dates" for a project that has none, edited in place: a small popover |
