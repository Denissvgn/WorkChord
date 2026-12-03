# CapacityIssue

**Location:** `frontend/src/types/gantt.ts:157`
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

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CapacityIssue (frontend/src/types/gantt.ts)"]
    n1["CapacityIssueList (frontend/src/components/planning/CapacityIssueList.tsx)"]
    n2["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n3["getApiCapacityIssues (frontend/src/utils/apiError.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_gantt.md"
    click n1 "../modules/CapacityIssueList.md"
    click n2 "../modules/PlanScheduleSection.md"
    click n3 "../modules/apiError.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_gantt](../modules/types_gantt.md) | 0 | `code`, `date_ranges`, `dates`, `hidden_iteration_count`, `iterations`, `message`, `profile_id`, `profile_name` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacityIssueList` | type_reference | [CapacityIssueList](../modules/CapacityIssueList.md) | — |
| `PlanScheduleSection` | import | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `getApiCapacityIssues` | type_reference | [apiError](../modules/apiError.md) | — |
