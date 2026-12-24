# TaskRouting

**Location:** `frontend/src/types/task.ts:601`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskRouting` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `schema_version` | `1` | Yes | — | — |
| `first_rung` | `RoutingRung \| null` | No | — | — |
| `escalation` | `RoutingRung[]` | Yes | — | — |
| `escalate_after_failed_runs` | `number` | Yes | — | — |
| `after_last_rung` | `string` | No | — | — |
| `reviewer` | `RoutingReviewer \| null` | No | — | — |
| `notes` | `string` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskRouting (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/TaskReassign.tsx"]
    n2["TaskRoutingSummary (frontend/src/components/tasks/TaskRoutingSummary.tsx)"]
    n3["frontend/src/components/team/TaskModelPicker.tsx"]
    n4["frontend/src/services/taskService.ts"]
    n5["routingChangeLines (frontend/src/utils/routingCheck.ts)"]
    n6["routingShape (frontend/src/utils/routingCheck.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskReassign.md"
    click n2 "../modules/TaskRoutingSummary.md"
    click n3 "../modules/TaskModelPicker.md"
    click n4 "../modules/taskService.md"
    click n5 "../modules/routingCheck.md"
    click n6 "../modules/routingCheck.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `after_last_rung`, `escalate_after_failed_runs`, `escalation`, `first_rung`, `notes`, `reviewer`, `schema_version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskReassign` | import | [TaskReassign](../modules/TaskReassign.md) | — |
| `TaskRoutingSummary` | type_reference | [TaskRoutingSummary](../modules/TaskRoutingSummary.md) | — |
| `TaskModelPicker` | import | [TaskModelPicker](../modules/TaskModelPicker.md) | — |
| `taskService` | import | [taskService](../modules/taskService.md) | — |
| `routingChangeLines` | type_reference | [routingCheck](../modules/routingCheck.md) | — |
| `routingShape` | type_reference | [routingCheck](../modules/routingCheck.md) | — |
