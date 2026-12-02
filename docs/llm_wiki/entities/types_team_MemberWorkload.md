# MemberWorkload

**Location:** `frontend/src/types/team.ts:145`
**Kind:** Interface
**Bases:** —
**Module:** [types_team](../modules/types_team.md)

## Description

_Auto-generated from `MemberWorkload` in `frontend/src/types/team.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `team_member_id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `capacity_days` | `number` | Yes | — | — |
| `allocated_days` | `number` | Yes | — | — |
| `free_days` | `number` | Yes | — | — |
| `workload_status` | `'green' \| 'yellow' \| 'red'` | Yes | — | — |
| `workload_percent` | `number` | Yes | — | — |
| `capacity_hours` | `number` | No | — | — |
| `allocated_hours` | `number` | No | — | — |
| `free_hours` | `number` | No | — | — |
| `nominal_day_hours` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["MemberWorkload (frontend/src/types/team.ts)"]
    n1["CapacityTable (frontend/src/components/capacity/CapacityTable.tsx)"]
    n2["frontend/src/components/capacity/TeamList.tsx"]
    n3["frontend/src/components/planning/PlanBlockersSection.tsx"]
    n4["frontend/src/services/teamService.ts"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/types_team.md"
    click n1 "../modules/CapacityTable.md"
    click n2 "../modules/TeamList.md"
    click n3 "../modules/PlanBlockersSection.md"
    click n4 "../modules/teamService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_team](../modules/types_team.md) | 0 | `allocated_days`, `allocated_hours`, `capacity_days`, `capacity_hours`, `free_days`, `free_hours`, `name`, `nominal_day_hours`, `team_member_id`, `workload_percent`, `workload_status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacityTable` | type_reference | [CapacityTable](../modules/CapacityTable.md) | — |
| `TeamList` | import | [TeamList](../modules/TeamList.md) | — |
| `PlanBlockersSection` | import | [PlanBlockersSection](../modules/PlanBlockersSection.md) | — |
| `teamService` | import | [teamService](../modules/teamService.md) | — |
