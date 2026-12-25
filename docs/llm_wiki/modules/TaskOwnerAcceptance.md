# TaskOwnerAcceptance Module

**Path:** `frontend/src/components/tasks/TaskOwnerAcceptance.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskOwnerAcceptance.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/mutationFeedback` | `MutationFeedbackMeta` | Declaration | erased |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskActionAvailability` | Declaration | erased |
| `../../utils/apiError` | `getApiErrorMessage`, `getApiNextStep` | — | compiler-dependent |
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/Input` | `Input` | — | compiler-dependent |
| `./RefusalNextStepNote` | `RefusalNextStepNote` | — | compiler-dependent |
| `./closedAcceptance` | `completedProgress` | — | compiler-dependent |
| `./useDraftDismissal` | `useActiveMount` | — | compiler-dependent |
| `@tanstack/react-query` | `useMutation` | — | compiler-dependent |
| `react` | `Ref` | Specifier | compiler-dependent |
| `react` | `useId`, `useState` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OWN_WORK_STEP`, `TaskOwnerAcceptance`, `VERIFIED_PUBLISHER_CODE` |
| Constants | `VERIFIED_PUBLISHER_CODE`, `OWN_WORK_STEP`, `EVIDENCE_CODES` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/common/Input.tsx"]
    n2["frontend/src/components/tasks/closedAcceptance.ts"]
    n3["frontend/src/components/tasks/RefusalNextStepNote.tsx"]
    n4["frontend/src/components/tasks/TaskOwnerAcceptance.tsx"]
    n5["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n6["frontend/src/components/tasks/useDraftDismissal.ts"]
    n7["frontend/src/features/identity/identityContext.ts"]
    n8["frontend/src/features/mutationFeedback.ts"]
    n9["frontend/src/services/taskService.ts"]
    n10["frontend/src/types/task.ts"]
    n11["frontend/src/utils/apiError.ts"]
    n2 --> n10
    n3 --> n10
    n4 --> n0
    n4 --> n1
    n4 --> n2
    n4 --> n3
    n4 --> n6
    n4 --> n7
    n4 --> n8
    n4 --> n9
    n4 --> n10
    n4 --> n11
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n3
    n5 --> n4
    n5 --> n6
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n5 --> n11
    n9 --> n10
    n11 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/Input.md"
    click n2 "../modules/closedAcceptance.md"
    click n3 "../modules/RefusalNextStepNote.md"
    click n4 "../modules/TaskOwnerAcceptance.md"
    click n5 "../modules/TaskWorkPanel.md"
    click n6 "../modules/useDraftDismissal.md"
    click n7 "../modules/identityContext.md"
    click n8 "../modules/mutationFeedback.md"
    click n9 "../modules/taskService.md"
    click n10 "../modules/types_task.md"
    click n11 "../modules/apiError.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [Input](../modules/Input.md) |
| Outbound | [closedAcceptance](../modules/closedAcceptance.md) |
| Outbound | [RefusalNextStepNote](../modules/RefusalNextStepNote.md) |
| Outbound | [useDraftDismissal](../modules/useDraftDismissal.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [mutationFeedback](../modules/mutationFeedback.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [apiError](../modules/apiError.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `TaskOwnerAcceptance` | <pre><code>&#40;&#123; task&#44; disabled&#44; disabledReasons &#61; &#91;&#93;&#44; ownWork&#44; sectionRef&#44; onPending&#44; onUpdated&#44; onReload &#125;&#58; &#123;&#10;    task&#58; Task&#59; disabled&#58; boolean&#59; &#47;&#42;&#42; Why the action is disabled for a reason outside this form&#44; such as unsaved progress&#46; &#42;&#47; disabledReasons&#63;&#58; string&#91;&#93;&#59;&#10;    &#47;&#42;&#42; Set for the owner&#39;s own work&#58; whether the server would accept it now&#44; and what is missing&#46; &#42;&#47;&#10;    ownWork&#63;&#58; TaskActionAvailability&#59;&#10;    sectionRef&#63;&#58; Ref&#60;HTMLElement&#62;&#59; onPending&#58; &#40;pending&#58; boolean&#41; &#61;&#62; void&#59; onUpdated&#58; &#40;task&#58; Task&#41; &#61;&#62; void&#59; onReload&#63;&#58; &#40;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Accepting resolved work as an owner: while the different-publisher policy stays on, or, with `ownWork`, |
