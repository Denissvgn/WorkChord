# TaskApprovalsPanel Module

**Path:** `frontend/src/components/tasks/TaskApprovalsPanel.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskApprovalsPanel.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskApprovalRecord`, `TaskApprovals` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `normalizeApiError` | — | compiler-dependent |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/Textarea` | `Textarea` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./ownerApproval` | `approvalsHeadingId`, `approvalsKey`, `awaitsItsStart`, `isCurrentApproval` | — | compiler-dependent |
| `./useDraftDismissal` | `useActiveMount` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation`, `useQuery`, `useQueryClient` | — | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ClosingAction`, `TaskApprovalsPanel` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/TaskApprovalsPanel.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (3) |
| Outbound | `frontend` (11) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ClosingAction](../entities/ClosingAction.md) | Type alias | 17 | `'accept_as_owner' \| 'accept' \| 'finish' \| 'unavailable'` | What closes the task in its present state: the owner acceptance, an ordinary Accept, finishing the work first, or nothing this person can use now. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskApprovalsPanel` | <pre><code>&#40;&#123; task&#44; canRecord&#44; disabled&#44; onPending&#44; closingAction &#61; null&#44; onGoToClosing &#125;&#58; &#123;&#10;    task&#58; Task&#59; canRecord&#58; boolean&#59; disabled&#58; boolean&#59; onPending&#58; &#40;pending&#58; boolean&#41; &#61;&#62; void&#59;&#10;    closingAction&#63;&#58; ClosingAction &#124; null&#59; onGoToClosing&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | The owner's approvals recorded on this task by an operator or the project's PM agent and, for someone who may |
