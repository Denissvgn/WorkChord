# ScheduleDecisionExplanation

**Location:** `frontend/src/types/gantt.ts:240`
**Kind:** Interface
**Bases:** —
**Module:** [types_gantt](../modules/types_gantt.md)

## Description

_Auto-generated from `ScheduleDecisionExplanation` in `frontend/src/types/gantt.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `task_title` | `string` | Yes | — | — |
| `decision_type` | `string` | Yes | — | — |
| `explanation` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ScheduleDecisionExplanation (frontend/src/types/gantt.ts)"]
    n1["frontend/src/components/gantt/ScheduleExplanationDetails.tsx"]
    n2["frontend/src/components/tasks/effortDisplay.test.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_gantt.md"
    click n1 "../modules/ScheduleExplanationDetails.md"
    click n2 "../modules/effortDisplay.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_gantt](../modules/types_gantt.md) | 0 | `decision_type`, `explanation`, `task_id`, `task_title` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `ScheduleExplanationDetails` | import | [ScheduleExplanationDetails](../modules/ScheduleExplanationDetails.md) | — |
| `effortDisplay.test` | import | [effortDisplay.test](../modules/effortDisplay.test.md) | — |
