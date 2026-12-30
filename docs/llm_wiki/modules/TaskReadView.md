# TaskReadView Module

**Path:** `frontend/src/components/tasks/TaskReadView.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskReadView.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../navigation/useCurrentAddress` | `useChangeSearchParams` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskBrief` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `normalizeApiError` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate`, `formatDateTime` | — | compiler-dependent |
| `../../utils/taskState` | `isEndedState`, `stateOf` | — | compiler-dependent |
| `../../utils/workNumbers` | `formatDecimal`, `formatEffortDays` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../common/DisabledControl` | `DisabledControl` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../feedback/toast` | `useToast` | — | compiler-dependent |
| `../team/TeamRecordLink` | `TeamRecordLink` | — | compiler-dependent |
| `../ui/tone` | `pillToneClassName`, `STATE_TONE` | — | compiler-dependent |
| `./AcceptedCriteria` | `AcceptedCriteria` | — | compiler-dependent |
| `./DeliveryDependencies` | `DeliveryDependencies` | — | compiler-dependent |
| `./GitHubReconciliationPanel` | `GitHubReconciliationPanel` | — | compiler-dependent |
| `./OwnerApprovalNotice` | `OwnerApprovalNotice` | — | compiler-dependent |
| `./TaskAssigneeDisplay` | `TaskAssigneeDisplay` | — | compiler-dependent |
| `./TaskBriefEditor` | `TaskBriefEditor` | — | compiler-dependent |
| `./TaskDiscussion` | `TaskDiscussion` | — | compiler-dependent |
| `./TaskReassign` | `TaskReassign` | — | compiler-dependent |
| `./TaskRoutingSummary` | `TaskRoutingSummary` | — | compiler-dependent |
| `./TaskTimelinePanel` | `TaskTimelinePanel` | — | compiler-dependent |
| `./TaskWorkPanel` | `TaskWorkPanel` | — | compiler-dependent |
| `./TimeEntriesPanel` | `TimeEntriesPanel` | — | compiler-dependent |
| `./WaitingWorkNotice` | `WaitingWorkNotice` | — | compiler-dependent |
| `./closedAcceptance` | `isClosedAccepted` | — | compiler-dependent |
| `./ownerApproval` | `approvalsHeadingId`, `useOwnerApproval` | — | compiler-dependent |
| `./taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `./taskRowParts` | `TaskStateChipBadge` | — | compiler-dependent |
| `./taskViewSession` | `TaskViewSession`, `TaskViewSessionUpdate` | Specifier | compiler-dependent |
| `./taskViewSession` | `useTaskViewSession` | — | compiler-dependent |
| `./useTaskAssigneeDisplay` | `useTaskAssigneeDisplay` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `clsx` | `clsx` | — | compiler-dependent |
| `lucide-react` | `Link2`, `Pencil` | — | compiler-dependent |
| `react` | `useEffect`, `useMemo`, `useRef`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `useSearchParams` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TASK_PART_PARAM`, `TaskReadView`, `TaskViewPart` |
| Constants | `TASK_PART_PARAM`, `PARTS`, `NEXT_TRANSITION` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/TaskReadView.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TaskReadView.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (14) |
| Outbound | `frontend` (36) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 6 | 0 |

> All 50 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [TaskViewPart](../entities/TaskViewPart.md) | Type alias | 44 | `'brief' \| 'work' \| 'activity'` | — |
| [DraftSection](../entities/DraftSection.md) | Type alias | 70 | `'work' \| 'dependencies' \| 'time' \| 'discussion'` | Sections that can hold an unsaved draft. Each reports its own flag, so one section cannot clear another's. |
| [SectionDirty](../entities/SectionDirty.md) | Type alias | 72 | `{ taskId: number; sections: Partial<Record<DraftSection, boolean>> }` | Dirty flags for the task they were reported for; flags from another task never count. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskReadView` | <pre><code>&#40;&#123; task&#44; draftKey&#44; session&#58; heldSession&#44; onSession&#58; onHeldSession&#44; onTaskUpdated&#44; onOpenTask&#44; onEditAll&#44; onDirty&#44; onPending&#44; onReload &#125;&#58; &#123;&#10;    &#47;&#42;&#42; Panel state held by the drawer across version remounts&#59; the view keeps its own when none is given&#46; &#42;&#47;&#10;    session&#63;&#58; TaskViewSession&#59;&#10;    onSession&#63;&#58; TaskViewSessionUpdate&#59;&#10;    task&#58; Task&#59;&#10;    draftKey&#58; string &#124; null&#59;&#10;    onTaskUpdated&#58; &#40;task&#58; Task&#41; &#61;&#62; void&#59;&#10;    &#47;&#42;&#42; Opens another task from a link in this view&#44; such as a superseded task&#39;s successor&#59; the drawer closes and navigates&#46; &#42;&#47;&#10;    onOpenTask&#63;&#58; &#40;taskId&#58; number&#44; part&#63;&#58; &#39;work&#39;&#41; &#61;&#62; void&#59;&#10;    onEditAll&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    onDirty&#58; &#40;dirty&#58; boolean&#41; &#61;&#62; void&#59;&#10;    onPending&#58; &#40;pending&#58; boolean&#41; &#61;&#62; void&#59;&#10;    onReload&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Read-first task view: Brief, Work & review, Activity. Nothing is an input |
