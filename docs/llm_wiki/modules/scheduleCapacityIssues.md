# scheduleCapacityIssues Module

**Path:** `frontend/src/features/planningMasters/scheduleCapacityIssues.ts`

## Description

_Auto-generated from `frontend/src/features/planningMasters/scheduleCapacityIssues.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/gantt` | `CapacityIssue` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `ADVISORY_CAPACITY_ISSUE_CODES`, `blockingCapacityIssues` |
| Constants | `ADVISORY_CAPACITY_ISSUE_CODES` |
| Module calls | `ADVISORY_CAPACITY_ISSUE_CODES = Set` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n1["frontend/src/features/planningMasters/scheduleCapacityIssues.test.ts"]
    n2["frontend/src/features/planningMasters/scheduleCapacityIssues.ts"]
    n3["frontend/src/types/gantt.ts"]
    n0 --> n2
    n0 --> n3
    n1 --> n2
    n2 --> n3
    click n0 "../modules/PlanScheduleSection.md"
    click n1 "../modules/scheduleCapacityIssues.test.md"
    click n2 "../modules/scheduleCapacityIssues.md"
    click n3 "../modules/types_gantt.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [PlanScheduleSection](../modules/PlanScheduleSection.md) |
| Inbound | [scheduleCapacityIssues.test](../modules/scheduleCapacityIssues.test.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `blockingCapacityIssues` | `(issues: CapacityIssue[] = [])` | — | — |
