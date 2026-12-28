# TaskOwnWork.test Module

**Path:** `frontend/src/components/tasks/TaskOwnWork.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskOwnWork.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityContext` | `IdentityContext` | — | compiler-dependent |
| `../../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskActionAvailability` | Declaration | erased |
| `./OwnerApprovalNotice` | `OwnerApprovalNotice` | — | compiler-dependent |
| `./TaskWorkPanel` | `TaskWorkPanel` | — | compiler-dependent |
| `./ownerApproval` | `useOwnerApproval` | — | compiler-dependent |
| `./taskEditorContract` | `emptyTaskBrief` | — | compiler-dependent |
| `@testing-library/react` | `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |
| Unresolved `dynamic-import` | — (line 13; deferred) | — | unclassified |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `criteria`, `decision`, `ownReview`, `owner` |
| Module calls | `mock`, `mock`, `criteria = map`, `describe.each(['en', 'ru'])` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/ownerApproval.ts"]
    n1["frontend/src/components/tasks/OwnerApprovalNotice.tsx"]
    n2["frontend/src/components/tasks/taskEditorContract.ts"]
    n3["frontend/src/components/tasks/TaskOwnWork.test.tsx"]
    n4["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n5["frontend/src/features/identity/identityContext.ts"]
    n6["frontend/src/features/identity/identityService.ts"]
    n7["frontend/src/i18n/i18n.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/task.ts"]
    n0 --> n9
    n1 --> n0
    n1 --> n5
    n1 --> n9
    n2 --> n9
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n3 --> n4
    n3 --> n5
    n3 --> n6
    n3 --> n7
    n3 --> n8
    n3 --> n9
    n4 --> n5
    n4 --> n9
    n5 --> n6
    n8 --> n5
    n8 --> n6
    n8 --> n7
    click n0 "../modules/tasks_ownerApproval.md"
    click n1 "../modules/OwnerApprovalNotice.md"
    click n2 "../modules/taskEditorContract.md"
    click n3 "../modules/TaskOwnWork.test.md"
    click n4 "../modules/TaskWorkPanel.md"
    click n5 "../modules/identityContext.md"
    click n6 "../modules/identityService.md"
    click n7 "../modules/i18n.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) |
| Outbound | [OwnerApprovalNotice](../modules/OwnerApprovalNotice.md) |
| Outbound | [taskEditorContract](../modules/taskEditorContract.md) |
| Outbound | [TaskWorkPanel](../modules/TaskWorkPanel.md) |
| Outbound | [identityContext](../modules/identityContext.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
