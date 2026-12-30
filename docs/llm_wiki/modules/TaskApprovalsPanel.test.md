# TaskApprovalsPanel.test Module

**Path:** `frontend/src/components/tasks/TaskApprovalsPanel.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/TaskApprovalsPanel.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/workspaceQueryPolicy` | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `ensureLanguageResources` | — | compiler-dependent |
| `../../test/fixtures/ownerApproval` | `approvalRecord`, `gateTask`, `noRecord`, `oneRecord`, `recordActions`, `waitsForGate` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task`, `TaskApprovalRecord`, `TaskApprovals` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `./OwnerApprovalNotice` | `OwnerApprovalNotice` | — | compiler-dependent |
| `./TaskApprovalsPanel` | `TaskApprovalsPanel` | — | compiler-dependent |
| `./ownerApproval` | `useOwnerApproval` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service`, `task`, `stops` |
| Module calls | `service = hoisted`, `mock`, `describe`, `describe`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/ownerApproval.ts"]
    n1["frontend/src/components/tasks/OwnerApprovalNotice.tsx"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.test.tsx"]
    n3["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n4["frontend/src/features/workspaceQueryPolicy.ts"]
    n5["frontend/src/i18n/i18n.ts"]
    n6["frontend/src/test/fixtures/ownerApproval.ts"]
    n7["frontend/src/test/identityFixtures.ts"]
    n8["frontend/src/test/renderWithProviders.tsx"]
    n9["frontend/src/types/task.ts"]
    n10["frontend/src/utils/formatDate.ts"]
    n0 --> n9
    n1 --> n0
    n1 --> n9
    n2 --> n0
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n2 --> n8
    n2 --> n9
    n2 --> n10
    n3 --> n0
    n3 --> n9
    n3 --> n10
    n6 --> n9
    n8 --> n5
    click n0 "../modules/tasks_ownerApproval.md"
    click n1 "../modules/OwnerApprovalNotice.md"
    click n2 "../modules/TaskApprovalsPanel.test.md"
    click n3 "../modules/TaskApprovalsPanel.md"
    click n4 "../modules/workspaceQueryPolicy.md"
    click n5 "../modules/i18n.md"
    click n6 "../modules/fixtures_ownerApproval.md"
    click n7 "../modules/identityFixtures.md"
    click n8 "../modules/renderWithProviders.md"
    click n9 "../modules/types_task.md"
    click n10 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) |
| Outbound | [OwnerApprovalNotice](../modules/OwnerApprovalNotice.md) |
| Outbound | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) |
| Outbound | [workspaceQueryPolicy](../modules/workspaceQueryPolicy.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |
