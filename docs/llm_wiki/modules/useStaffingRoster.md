# useStaffingRoster Module

**Path:** `frontend/src/components/capacity/useStaffingRoster.ts`

## Description

_Auto-generated from `frontend/src/components/capacity/useStaffingRoster.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/operatingTeamService` | `actorDirectoryKey`, `operatingTeamKey`, `operatingTeamService` | — | compiler-dependent |
| `../../services/projectService` | `projectService` | — | compiler-dependent |
| `@tanstack/react-query` | `useQuery` | — | compiler-dependent |
| `react` | `useMemo` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `useStaffingRoster` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/capacity/PlanQuickAddCapacity.tsx"]
    n1["frontend/src/components/capacity/StaffingRoster.tsx"]
    n2["frontend/src/components/capacity/TeamForm.tsx"]
    n3["frontend/src/components/capacity/useStaffingRoster.ts"]
    n4["frontend/src/components/iteration/IterationImportDialog.tsx"]
    n5["frontend/src/components/tasks/TaskForm.tsx"]
    n6["frontend/src/components/tasks/TaskReassign.tsx"]
    n7["frontend/src/components/team/ImportTeamModal.tsx"]
    n8["frontend/src/services/operatingTeamService.ts"]
    n9["frontend/src/services/projectService.ts"]
    n0 --> n1
    n0 --> n3
    n0 --> n8
    n1 --> n3
    n2 --> n1
    n2 --> n3
    n2 --> n8
    n3 --> n8
    n3 --> n9
    n4 --> n1
    n4 --> n3
    n4 --> n8
    n5 --> n1
    n5 --> n3
    n5 --> n8
    n5 --> n9
    n6 --> n1
    n6 --> n3
    n7 --> n1
    n7 --> n3
    n7 --> n8
    click n0 "../modules/PlanQuickAddCapacity.md"
    click n1 "../modules/StaffingRoster.md"
    click n2 "../modules/TeamForm.md"
    click n3 "../modules/useStaffingRoster.md"
    click n4 "../modules/IterationImportDialog.md"
    click n5 "../modules/TaskForm.md"
    click n6 "../modules/TaskReassign.md"
    click n7 "../modules/ImportTeamModal.md"
    click n8 "../modules/operatingTeamService.md"
    click n9 "../modules/projectService.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanQuickAddCapacity](../modules/PlanQuickAddCapacity.md) |
| Inbound | [StaffingRoster](../modules/StaffingRoster.md) |
| Inbound | [TeamForm](../modules/TeamForm.md) |
| Inbound | [IterationImportDialog](../modules/IterationImportDialog.md) |
| Inbound | [TaskForm](../modules/TaskForm.md) |
| Inbound | [TaskReassign](../modules/TaskReassign.md) |
| Inbound | [ImportTeamModal](../modules/ImportTeamModal.md) |
| Outbound | [operatingTeamService](../modules/operatingTeamService.md) |
| Outbound | [projectService](../modules/projectService.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 2 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `useStaffingRoster` | `(projectId?: number \| null, enabled = true)` | — | — |
