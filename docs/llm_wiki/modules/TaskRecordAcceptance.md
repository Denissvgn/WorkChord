# TaskRecordAcceptance Module

**Path:** `frontend/src/components/tasks/TaskRecordAcceptance.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskRecordAcceptance.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../../utils/describeRefusal` | `describeRefusal` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `../common/TechnicalDetails` | `TechnicalDetails` | — | compiler-dependent |
| `./useDraftDismissal` | `useActiveMount` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation` | — | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `TaskRecordAcceptance` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/common/TechnicalDetails.tsx"]
    n3["frontend/src/components/tasks/TaskRecordAcceptance.tsx"]
    n4["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n5["frontend/src/components/tasks/useDraftDismissal.ts"]
    n6["frontend/src/features/identity/identityContext.ts"]
    n7["frontend/src/features/mutationFeedback.ts"]
    n8["frontend/src/services/taskService.ts"]
    n9["frontend/src/types/task.ts"]
    n10["frontend/src/utils/describeRefusal.ts"]
    n2 --> n10
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n3 --> n10
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n5
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n8 --> n9
    n10 --> n9
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/TechnicalDetails.md"
    click n3 "../modules/TaskRecordAcceptance.md"
    click n4 "../modules/TaskWorkPanel.md"
    click n5 "../modules/useDraftDismissal.md"
    click n6 "../modules/identityContext.md"
    click n7 "../modules/mutationFeedback.md"
    click n8 "../modules/taskService.md"
    click n9 "../modules/types_task.md"
    click n10 "../modules/describeRefusal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [TechnicalDetails](../modules/TechnicalDetails.md) |
| Outbound | [useDraftDismissal](../modules/useDraftDismissal.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [mutationFeedback](../modules/mutationFeedback.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [describeRefusal](../modules/describeRefusal.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskRecordAcceptance` | <pre><code>&#40;&#123; task&#44; disabled&#44; onPending&#44; onUpdated &#125;&#58; &#123;&#10;    task&#58; Task&#59; disabled&#58; boolean&#59; onPending&#58; &#40;pending&#58; boolean&#41; &#61;&#62; void&#59; onUpdated&#58; &#40;task&#58; Task&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Records the acceptance that was given for closed work whose acceptance is unknown. The task stays |
