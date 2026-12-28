# OwnerApprovalNotice.test Module

**Path:** `frontend/src/components/tasks/OwnerApprovalNotice.test.tsx`

## Description

_Auto-generated from `frontend/src/components/tasks/OwnerApprovalNotice.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/identity/identityService` | `WorkspaceIdentity` | Declaration | erased |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/ownerApproval` | `approvalTask`, `approvalWait`, `approvalsRead`, `earlierRecord`, `gateTask`, `gateWait`, `noRecord`, `oneRecord`, `recordActions`, `waitsForGate` | — | compiler-dependent |
| `../../test/identityFixtures` | `confirmedLocalIdentity`, `localIdentity`, `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `createTestQueryClient`, `renderWithProviders` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `./TaskReadView` | `TaskReadView` | — | compiler-dependent |
| `./ownerApproval` | `approvalsKey` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `react-router-dom` | `useLocation` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `service` |
| Module calls | `service = hoisted`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/tasks/ownerApproval.ts"]
    n1["frontend/src/components/tasks/OwnerApprovalNotice.test.tsx"]
    n2["frontend/src/components/tasks/TaskReadView.tsx"]
    n3["frontend/src/features/identity/identityService.ts"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/fixtures/ownerApproval.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/task.ts"]
    n0 --> n8
    n1 --> n0
    n1 --> n2
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n1 --> n8
    n2 --> n0
    n2 --> n8
    n5 --> n8
    n6 --> n3
    n7 --> n3
    n7 --> n4
    click n0 "../modules/tasks_ownerApproval.md"
    click n1 "../modules/OwnerApprovalNotice.test.md"
    click n2 "../modules/TaskReadView.md"
    click n3 "../modules/identityService.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/fixtures_ownerApproval.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [tasks_ownerApproval](../modules/tasks_ownerApproval.md) |
| Outbound | [TaskReadView](../modules/TaskReadView.md) |
| Outbound | [identityService](../modules/identityService.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 3 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ViewOptions](../entities/ViewOptions.md) | Interface | 42 | — | — |
