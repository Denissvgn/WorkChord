# PrerequisiteAcceptanceFlag

**Location:** `frontend/src/types/task.ts:230`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

A prerequisite whose acceptance, which this work started on, was withdrawn or replaced.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `task_id` | `number` | Yes | — | — |
| `title` | `string` | Yes | — | — |
| `reason` | `'acceptance_withdrawn' \| 'acceptance_superseded'` | Yes | — | — |
| `approval_id` | `number \| null` | No | — | — |
| `current_approval_id` | `number \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PrerequisiteAcceptanceFlag (frontend/src/types/task.ts)"]
    n1["frontend/src/types/gantt.ts"]
    n1 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/types_gantt.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `approval_id`, `current_approval_id`, `reason`, `task_id`, `title` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `gantt` | import | [types_gantt](../modules/types_gantt.md) | — |
