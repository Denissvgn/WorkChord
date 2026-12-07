# CapacityIssueIteration

**Location:** `frontend/src/types/gantt.ts:152`
**Kind:** Interface
**Bases:** —
**Module:** [types_gantt](../modules/types_gantt.md)

## Description

An iteration that shares a person's capacity on the days in conflict.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `iteration_id` | `number` | Yes | — | — |
| `name` | `string` | Yes | — | — |
| `start_date` | `string` | Yes | — | — |
| `end_date` | `string` | Yes | — | — |
| `availability_percent` | `number` | Yes | — | — |
| `is_current` | `boolean` | Yes | — | — |
| `closable` | `boolean` | No | — | — |
| `revision` | `number` | No | — | — |
| `can_close` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CapacityIssueIteration (frontend/src/types/gantt.ts)"]
    n1["frontend/src/components/planning/CapacityIssueList.tsx"]
    n1 --> n0
    click n0 "../modules/types_gantt.md"
    click n1 "../modules/CapacityIssueList.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_gantt](../modules/types_gantt.md) | 0 | `availability_percent`, `can_close`, `closable`, `end_date`, `is_current`, `iteration_id`, `name`, `revision`, `start_date` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacityIssueList` | import | [CapacityIssueList](../modules/CapacityIssueList.md) | — |
