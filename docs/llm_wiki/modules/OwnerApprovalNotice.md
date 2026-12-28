# OwnerApprovalNotice Module

**Path:** `frontend/src/components/tasks/OwnerApprovalNotice.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/OwnerApprovalNotice.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `useIdentity` | — | compiler-dependent |
| `../../features/identity/useReadOnly` | `useReadOnly` | — | compiler-dependent |
| `../../features/scope/useScopeLink` | `useScopeLink` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../common/Button` | `Button` | — | compiler-dependent |
| `./ownerApproval` | `OwnerApproval`, `WaitingGate` | Declaration | erased |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `lucide-react` | `LoaderCircle` | — | compiler-dependent |
| `react` | `MouseEvent` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |
| `react-router-dom` | `Link` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `OwnerApprovalNotice` |
| Constants | `GATE_TEXT` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/common/Button.tsx"]
    n1["frontend/src/components/tasks/ownerApproval.ts"]
    n2["frontend/src/components/tasks/OwnerApprovalNotice.tsx"]
    n3["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n4["frontend/src/components/tasks/TaskOwnWork.test.tsx"]
    n5["frontend/src/components/tasks/TaskReadView.tsx"]
    n6["frontend/src/features/identity/identityContext.ts"]
    n7["frontend/src/features/identity/useReadOnly.ts"]
    n8["frontend/src/features/scope/useScopeLink.ts"]
    n9["frontend/src/services/taskService.ts"]
    n10["frontend/src/types/task.ts"]
    n1 --> n9
    n1 --> n10
    n2 --> n0
    n2 --> n1
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n3 --> n1
    n3 --> n2
    n3 --> n10
    n4 --> n1
    n4 --> n2
    n4 --> n6
    n4 --> n10
    n5 --> n0
    n5 --> n1
    n5 --> n2
    n5 --> n7
    n5 --> n8
    n5 --> n9
    n5 --> n10
    n7 --> n6
    n9 --> n10
    click n0 "../modules/Button.md"
    click n1 "../modules/tasks_ownerApproval.md"
    click n2 "../modules/OwnerApprovalNotice.md"
    click n3 "../modules/TaskApprovalsPanel.test.md"
    click n4 "../modules/TaskOwnWork.test.md"
    click n5 "../modules/TaskReadView.md"
    click n6 "../modules/identityContext.md"
    click n7 "../modules/useReadOnly.md"
    click n8 "../modules/useScopeLink.md"
    click n9 "../modules/taskService.md"
    click n10 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [TaskApprovalsPanel.test](../modules/TaskApprovalsPanel.test.md) |
| Inbound | [TaskOwnWork.test](../modules/TaskOwnWork.test.md) |
| Inbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [useReadOnly](../modules/useReadOnly.md) |
| Outbound | [useScopeLink](../modules/useScopeLink.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 5 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `OwnerApprovalNotice` | <pre><code>&#40;&#123; task&#44; approval&#44; onRecord&#44; recordDisabled &#61; false&#44; onOpenTask &#125;&#58; &#123;&#10;    task&#58; Task&#59; approval&#58; OwnerApproval&#59;&#10;    &#47;&#42;&#42; Shows the Owner approvals section of this task&#46; &#42;&#47;&#10;    onRecord&#58; &#40;&#41; &#61;&#62; void&#59;&#10;    recordDisabled&#63;&#58; boolean&#59;&#10;    &#47;&#42;&#42; Opens a prerequisite&#39;s Work &#38; review in place of following the link&#46; &#42;&#47;&#10;    onOpenTask&#63;&#58; &#40;taskId&#58; number&#44; part&#58; &#39;work&#39;&#41; &#61;&#62; void&#59;&#10;&#125;&#41;</code></pre> | — | Where the task view states an owner's approval, above its parts: whether this task's own gate has one, which |
