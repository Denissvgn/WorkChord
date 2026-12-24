# CapacityIssue

**Location:** `frontend/src/types/gantt.ts:178`
**Kind:** Interface
**Bases:** —
**Module:** [types_gantt](../modules/types_gantt.md)

## Description

_Auto-generated from `CapacityIssue` in `frontend/src/types/gantt.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `profile_id` | `number \| null` | Yes | — | — |
| `code` | `string` | Yes | — | — |
| `message` | `string` | Yes | — | — |
| `dates` | `string[]` | No | — | — |
| `profile_name` | `string \| null` | No | — | — |
| `date_ranges` | `{ start_date: string; end_date: string }[]` | No | — | — |
| `iterations` | `CapacityIssueIteration[]` | No | — | — |
| `hidden_iteration_count` | `number` | No | — | — |
| `tasks` | `CapacityIssueTask[]` | No | — | — |
| `hidden_task_count` | `number` | No | — | — |
| `task_ids` | `number[]` | No | — | — |
| `missing_calendar_years` | `number[]` | No | — | — |
| `scope` | `'forecast'` | No | — | — |
| `forecast_date` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CapacityIssue (frontend/src/types/gantt.ts)"]
    n1["frontend/src/components/planning/CapacityIssueList.test.tsx"]
    n2["CapacityIssueList (frontend/src/components/planning/CapacityIssueList.tsx)"]
    n3["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n4["blockingCapacityIssues (frontend/src/features/planningMasters/scheduleCapacityIssues.ts)"]
    n5["getApiCapacityIssues (frontend/src/utils/apiError.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/types_gantt.md"
    click n1 "../modules/CapacityIssueList.test.md"
    click n2 "../modules/CapacityIssueList.md"
    click n3 "../modules/PlanScheduleSection.md"
    click n4 "../modules/scheduleCapacityIssues.md"
    click n5 "../modules/apiError.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_gantt](../modules/types_gantt.md) | 0 | `code`, `date_ranges`, `dates`, `forecast_date`, `hidden_iteration_count`, `hidden_task_count`, `iterations`, `message`, `missing_calendar_years`, `profile_id`, `profile_name`, `scope` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacityIssueList.test` | import | [CapacityIssueList.test](../modules/CapacityIssueList.test.md) | — |
| `CapacityIssueList` | type_reference | [CapacityIssueList](../modules/CapacityIssueList.md) | — |
| `PlanScheduleSection` | import | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `blockingCapacityIssues` | type_reference | [scheduleCapacityIssues](../modules/scheduleCapacityIssues.md) | — |
| `getApiCapacityIssues` | type_reference | [apiError](../modules/apiError.md) | — |
