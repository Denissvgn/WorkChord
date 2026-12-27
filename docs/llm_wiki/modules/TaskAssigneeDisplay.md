# TaskAssigneeDisplay Module

**Path:** `frontend/src/components/tasks/TaskAssigneeDisplay.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskAssigneeDisplay.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/agentDispatch` | `AGENT_DISPATCH_LABEL_KEY` | — | compiler-dependent |
| `../../types/gantt` | `GanttTask` | Declaration | erased |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/workNumbers` | `formatEffortDays` | — | compiler-dependent |
| `../team/TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `./useTaskAssigneeDisplay` | `useTaskAssigneeDisplay` | — | compiler-dependent |
| `./useTaskDeliveryFacts` | `ListedDelivery` | Declaration | erased |
| `lucide-react` | `Bot`, `User` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskAssigneeDisplay` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/TaskAssigneeDisplay.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TaskAssigneeDisplay.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (5) |
| Outbound | `frontend` (7) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskAssigneeDisplay` | `({ task, iterationId, bar = false, durationDays, linkProfile = false, listed }: { task: Task \| GanttTask; iterationId: number \| null; bar?: boolean; linkProfile?: boolean; durationDays?: number; listed?: ListedDelivery })` | — | The same capacity identity and dispatch line used by the task row, with its Reviewer beside it. |
