# PlanBlockersSection.test Module

**Path:** `frontend/src/components/planning/PlanBlockersSection.test.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/PlanBlockersSection.test.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../features/workspaceQueryPolicy` | `createWorkspaceQueryClient`, `installWorkspaceQueryPolicy` | — | compiler-dependent |
| `../../i18n/i18n` | `i18n`, `changeAppLanguage` | — | compiler-dependent |
| `../../test/fixtures/ownerApproval` | `approvalRecord`, `approvalWait`, `gateTask`, `gateWait`, `noRecord`, `oneRecord`, `recordActions` | — | compiler-dependent |
| `../../test/identityFixtures` | `memberIdentity` | — | compiler-dependent |
| `../../test/renderWithProviders` | `renderWithProviders` | — | compiler-dependent |
| `../../types/iteration` | `IterationPlanningReadinessSummary` | Declaration | erased |
| `../../types/task` | `OwnerApprovalGate` | Declaration | erased |
| `../tasks/TaskApprovalsPanel` | `TaskApprovalsPanel` | — | compiler-dependent |
| `./PlanBlockersSection` | `PlanBlockersSection` | — | compiler-dependent |
| `@testing-library/react` | `act`, `screen`, `waitFor`, `within` | — | compiler-dependent |
| `vitest` | `afterEach`, `beforeEach`, `describe`, `expect`, `it`, `vi` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Constants | `api` |
| Module calls | `api = hoisted`, `mock`, `mock`, `beforeEach`, `afterEach`, `describe`, `describe` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanBlockersSection.test.tsx"]
    n1["frontend/src/components/planning/PlanBlockersSection.tsx"]
    n2["frontend/src/components/tasks/TaskApprovalsPanel.tsx"]
    n3["frontend/src/features/workspaceQueryPolicy.ts"]
    n4["frontend/src/i18n/i18n.ts"]
    n5["frontend/src/test/fixtures/ownerApproval.ts"]
    n6["frontend/src/test/identityFixtures.ts"]
    n7["frontend/src/test/renderWithProviders.tsx"]
    n8["frontend/src/types/iteration.ts"]
    n9["frontend/src/types/task.ts"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n0 --> n8
    n0 --> n9
    n1 --> n9
    n2 --> n9
    n5 --> n9
    n7 --> n4
    n8 --> n9
    click n0 "../modules/PlanBlockersSection.test.md"
    click n1 "../modules/PlanBlockersSection.md"
    click n2 "../modules/TaskApprovalsPanel.md"
    click n3 "../modules/workspaceQueryPolicy.md"
    click n4 "../modules/i18n.md"
    click n5 "../modules/fixtures_ownerApproval.md"
    click n6 "../modules/identityFixtures.md"
    click n7 "../modules/renderWithProviders.md"
    click n8 "../modules/types_iteration.md"
    click n9 "../modules/types_task.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [PlanBlockersSection](../modules/PlanBlockersSection.md) |
| Outbound | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) |
| Outbound | [workspaceQueryPolicy](../modules/workspaceQueryPolicy.md) |
| Outbound | [i18n](../modules/i18n.md) |
| Outbound | [fixtures_ownerApproval](../modules/fixtures_ownerApproval.md) |
| Outbound | [identityFixtures](../modules/identityFixtures.md) |
| Outbound | [renderWithProviders](../modules/renderWithProviders.md) |
| Outbound | [types_iteration](../modules/types_iteration.md) |
| Outbound | [types_task](../modules/types_task.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [Waits](../entities/Waits.md) | Type alias | 21 | `NonNullable<IterationPlanningReadinessSummary['owner_approval_waits']>` | — |
