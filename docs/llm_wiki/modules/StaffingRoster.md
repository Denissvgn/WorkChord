# StaffingRoster Module

**Path:** `frontend/src/components/capacity/StaffingRoster.tsx`

## Description

_Auto-generated from `frontend/src/components/capacity/StaffingRoster.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../common/Button` | `Button` | — | compiler-dependent |
| `../common/ButtonLink` | `ButtonLink` | — | compiler-dependent |
| `../feedback/QueryState` | `QueryErrorState`, `QueryLoadingState` | — | compiler-dependent |
| `./useStaffingRoster` | `useStaffingRoster` | Declaration | erased |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `StaffingRosterStatus` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/PlanQuickAddCapacity.tsx"]
    n1["frontend/src/components/capacity/StaffingRoster.tsx"]
    n2["frontend/src/components/capacity/TeamForm.tsx"]
    n3["frontend/src/components/capacity/useStaffingRoster.ts"]
    n4["frontend/src/components/common/Button.tsx"]
    n5["frontend/src/components/common/ButtonLink.tsx"]
    n6["frontend/src/components/feedback/QueryState.tsx"]
    n7["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n8["frontend/src/components/tasks/TaskForm.tsx"]
    n9["frontend/src/components/tasks/TaskReassign.tsx"]
    n10["frontend/src/components/team/ImportTeamModal.tsx"]
    n0 --> n1
    n0 --> n3
    n0 --> n4
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n2 --> n1
    n2 --> n3
    n2 --> n4
    n6 --> n4
    n7 --> n1
    n7 --> n3
    n7 --> n4
    n7 --> n6
    n8 --> n1
    n8 --> n3
    n8 --> n4
    n8 --> n6
    n9 --> n1
    n9 --> n3
    n9 --> n4
    n9 --> n6
    n10 --> n1
    n10 --> n3
    n10 --> n4
    click n0 "../modules/PlanQuickAddCapacity.md"
    click n1 "../modules/StaffingRoster.md"
    click n2 "../modules/TeamForm.md"
    click n3 "../modules/useStaffingRoster.md"
    click n4 "../modules/Button.md"
    click n5 "../modules/ButtonLink.md"
    click n6 "../modules/QueryState.md"
    click n7 "../modules/IterationImportDialog.md"
    click n8 "../modules/TaskForm.md"
    click n9 "../modules/TaskReassign.md"
    click n10 "../modules/ImportTeamModal.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanQuickAddCapacity](../modules/PlanQuickAddCapacity.md) |
| Inbound | [TeamForm](../modules/TeamForm.md) |
| Inbound | [IterationImportDialog](../modules/IterationImportDialog.md) |
| Inbound | [TaskForm](../modules/TaskForm.md) |
| Inbound | [TaskReassign](../modules/TaskReassign.md) |
| Inbound | [ImportTeamModal](../modules/ImportTeamModal.md) |
| Outbound | [useStaffingRoster](../modules/useStaffingRoster.md) |
| Outbound | [Button](../modules/Button.md) |
| Outbound | [ButtonLink](../modules/ButtonLink.md) |
| Outbound | [QueryState](../modules/QueryState.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `StaffingRosterStatus` | `({ roster }: { roster: ReturnType<typeof useStaffingRoster> })` | — | — |
