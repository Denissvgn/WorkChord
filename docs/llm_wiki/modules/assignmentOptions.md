# assignmentOptions Module

**Path:** `frontend/src/features/planningMasters/assignmentOptions.ts`

## Description

_Auto-generated from `frontend/src/features/planningMasters/assignmentOptions.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../services/labelService` | `labelService` | — | compiler-dependent |
| `../../services/taskService` | `taskService` | — | compiler-dependent |
| `../../services/teamService` | `teamService` | — | compiler-dependent |
| `../../types/task` | `Task` | Declaration | erased |
| `../../types/team` | `TeamMember` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `assignmentOptions` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanBlockersSection.tsx"]
    n1["frontend/src/features/planningMasters/assignmentOptions.ts"]
    n2["frontend/src/pages/PlanPage.tsx"]
    n3["frontend/src/services/labelService.ts"]
    n4["frontend/src/services/taskService.ts"]
    n5["frontend/src/services/teamService.ts"]
    n6["frontend/src/types/task.ts"]
    n7["frontend/src/types/team.ts"]
    n0 --> n1
    n0 --> n4
    n0 --> n5
    n0 --> n6
    n0 --> n7
    n1 --> n3
    n1 --> n4
    n1 --> n5
    n1 --> n6
    n1 --> n7
    n2 --> n0
    n2 --> n1
    n2 --> n5
    n2 --> n6
    n2 --> n7
    n4 --> n6
    n4 --> n7
    n5 --> n7
    n6 --> n7
    click n0 "../modules/PlanBlockersSection.md"
    click n1 "../modules/assignmentOptions.md"
    click n2 "../modules/PlanPage.md"
    click n3 "../modules/labelService.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/teamService.md"
    click n6 "../modules/types_task.md"
    click n7 "../modules/types_team.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanBlockersSection](../modules/PlanBlockersSection.md) |
| Inbound | [PlanPage](../modules/PlanPage.md) |
| Outbound | [labelService](../modules/labelService.md) |
| Outbound | [taskService](../modules/taskService.md) |
| Outbound | [teamService](../modules/teamService.md) |
| Outbound | [types_task](../modules/types_task.md) |
| Outbound | [types_team](../modules/types_team.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `assignmentOptions` | `(iterationId: number, unassigned: Task[], members: TeamMember[])` | — | — |
