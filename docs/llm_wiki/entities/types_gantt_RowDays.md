# RowDays

**Location:** `frontend/src/types/gantt.ts:202`
**Kind:** Interface
**Bases:** —
**Module:** [types_gantt](../modules/types_gantt.md)

## Description

One capacity row's work in tasks and whole working days; never converted to or from hours.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `member_id` | `number` | Yes | — | — |
| `task_count` | `number` | Yes | — | — |
| `occupied_days` | `number \| null` | Yes | — | — |
| `tasks_without_days` | `number \| null` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RowDays (frontend/src/types/gantt.ts)"]
    n1["frontend/src/components/planning/PlanScheduleSection.tsx"]
    n2["frontend/src/pages/PlanPage.test.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_gantt.md"
    click n1 "../modules/PlanScheduleSection.md"
    click n2 "../modules/PlanPage.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_gantt](../modules/types_gantt.md) | 0 | `member_id`, `occupied_days`, `task_count`, `tasks_without_days` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanScheduleSection` | import | [PlanScheduleSection](../modules/PlanScheduleSection.md) | — |
| `PlanPage.test` | import | [PlanPage.test](../modules/PlanPage.test.md) | — |
