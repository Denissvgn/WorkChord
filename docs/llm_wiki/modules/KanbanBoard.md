# KanbanBoard Module

**Path:** `frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../../features/firstRun/NextStepEmptyState` | `NextStepEmptyState` | — | compiler-dependent |
| `../../../features/firstRun/firstRunSteps` | `firstRunPlanHref` | — | compiler-dependent |
| `../../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../../features/mutationFeedback` | `feedbackMessage` | — | compiler-dependent |
| `../../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../../features/taskTransitions` | `canTransition` | — | compiler-dependent |
| `../../../services/labelService` | `labelService` | — | compiler-dependent |
| `../../../services/planningInputService` | `planningInputService` | — | compiler-dependent |
| `../../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../../types/task` | `Task`, `TaskBatchUpdateResponse`, `TaskStatus`, `TaskUpdate` | Declaration | erased |
| `../../../types/team` | `TeamMemberProfile` | Declaration | erased |
| `../../../utils/graphLimitError` | `isGraphLimitError` | — | compiler-dependent |
| `../../../utils/taskFilters` | `filterTaskBySearch` | — | compiler-dependent |
| `../../../utils/taskState` | `isEndedState`, `isStoppedState`, `stateOf` | — | compiler-dependent |
| `../../../utils/visibleWork` | `selectVisibleWork` | — | compiler-dependent |
| `../../common/Button` | `Button` | — | compiler-dependent |
| `../../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../../common/DisabledReason` | `DisabledReason` | — | compiler-dependent |
| `../../common/Modal` | `Modal` | — | compiler-dependent |
| `../../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `../../feedback/WorkFreshness` | `WorkFreshness` | — | compiler-dependent |
| `../../ui/InlineEmptyState` | `InlineEmptyState` | — | compiler-dependent |
| `../../ui/tone` | `STATUS_TONE` | — | compiler-dependent |
| `../AssigneePicker` | `AssigneePicker` | — | compiler-dependent |
| `../PagedTaskBrowser` | `PagedTaskBrowser` | — | compiler-dependent |
| `../TaskEditorDrawer` | `TaskEditorDrawer` | — | compiler-dependent |
| `../TaskFiltersBar` | `TaskFilters` | Declaration | erased |
| `./KanbanCard` | `BoardCardContext` | Declaration | erased |
| `./KanbanCard` | `KanbanCard` | — | compiler-dependent |
| `./KanbanColumn` | `KanbanColumn` | — | compiler-dependent |
| `./KanbanStoppedLane` | `KanbanStoppedLane` | — | compiler-dependent |
| `@dnd-kit/core` | `DragStartEvent`, `DragEndEvent` | Declaration | erased |
| `@dnd-kit/core` | `DndContext`, `closestCorners`, `KeyboardSensor`, `PointerSensor`, `useSensor`, `useSensors`, `DragOverlay`, `defaultDropAnimationSideEffects` | — | compiler-dependent |
| `@dnd-kit/sortable` | `sortableKeyboardCoordinates` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery`, `useMutation`, `useQueryClient` | — | compiler-dependent |
| `react` | `useState`, `useMemo`, `useId`, `useRef` | — | compiler-dependent |
| `react-dom` | `createPortal` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `KanbanBoard` |
| Constants | `COLUMNS` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/KanbanBoard/KanbanBoard.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/KanbanBoard.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (31) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 7 | 0 |

> All 34 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [KanbanBoardProps](../entities/KanbanBoardProps.md) | Interface | 52 | — | — |
| [ColumnId](../entities/ColumnId.md) | Type alias | 61 | `'planned-unassigned' \| 'planned-assigned' \| 'active' \| 'resolved' \| 'closed'` | — |
| [BoardTaskUpdate](../entities/BoardTaskUpdate.md) | Type alias | 74 | <pre><code>Pick&#60;TaskUpdate&#44; &#39;assignee&#95;id&#39;&#62; &#38; &#123;&#10;    status&#63;&#58; TaskStatus&#59;&#10;&#125;</code></pre> | — |
| [OwnershipSelection](../entities/OwnershipSelection.md) | Type alias | 78 | <pre><code>&#123;&#10;    task&#58; Task&#59;&#10;    updates&#58; BoardTaskUpdate&#59;&#10;    targetColumn&#58; ColumnId&#59;&#10;&#125;</code></pre> | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `KanbanBoard` | `({ iterationId, filters, onCreateTask, hasActiveFilters = false, onClearFilters }: KanbanBoardProps)` | — | — |
