# CapacityIssueList Module

**Path:** `frontend/src/components/planning/CapacityIssueList.tsx`

## Description

_Auto-generated from `frontend/src/components/planning/CapacityIssueList.tsx`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/gantt` | `CapacityIssue` | Declaration | erased |
| `../../utils/formatDate` | `formatDate` | — | compiler-dependent |
| `react-i18next` | `useTranslation` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `CapacityIssueList` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend/src/components/planning/CapacityIssueList.test.tsx"]
    n1["frontend/src/components/planning/CapacityIssueList.tsx"]
    n2["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n3["frontend/src/types/gantt.ts"]
    n4["frontend/src/utils/formatDate.ts"]
    n0 --> n1
    n1 --> n3
    n1 --> n4
    n2 --> n1
    n2 --> n3
    n2 --> n4
    click n0 "../modules/CapacityIssueList.test.md"
    click n1 "../modules/CapacityIssueList.md"
    click n2 "../modules/PlanScheduleSection.md"
    click n3 "../modules/types_gantt.md"
    click n4 "../modules/formatDate.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [CapacityIssueList.test](../modules/CapacityIssueList.test.md) |
| Inbound | [PlanScheduleSection](../modules/PlanScheduleSection.md) |
| Outbound | [types_gantt](../modules/types_gantt.md) |
| Outbound | [formatDate](../modules/formatDate.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| typescript | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `CapacityIssueList` | `({ issues }: { issues: CapacityIssue[] })` | — | Lists what blocks a schedule: for a shared-capacity conflict the person, the days in conflict and the iterations |
