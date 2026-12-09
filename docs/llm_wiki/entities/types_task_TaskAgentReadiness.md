# TaskAgentReadiness

**Location:** `frontend/src/types/task.ts:41`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskAgentReadiness` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `stage` | `TaskReadinessStage \| null` | No | — | — |
| `stage_reason` | `string \| null` | No | — | — |
| `blocker_codes` | `string[]` | No | — | — |
| `is_ready` | `boolean` | Yes | — | — |
| `definition_ready` | `boolean` | No | — | — |
| `start_ready` | `boolean` | No | — | — |
| `blockers` | `string[]` | Yes | — | — |
| `warnings` | `string[]` | Yes | — | — |
| `criteria` | `TaskAgentReadinessCriterion[]` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskAgentReadiness (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/TaskAgentReadinessBadge.test.tsx"]
    n2["TaskAgentReadinessBadge (frontend/src/components/tasks/TaskAgentReadinessBadge.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskAgentReadinessBadge.test.md"
    click n2 "../modules/TaskAgentReadinessBadge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `blocker_codes`, `blockers`, `criteria`, `definition_ready`, `is_ready`, `stage`, `stage_reason`, `start_ready`, `warnings` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskAgentReadinessBadge.test` | import | [TaskAgentReadinessBadge.test](../modules/TaskAgentReadinessBadge.test.md) | — |
| `TaskAgentReadinessBadge` | type_reference | [TaskAgentReadinessBadge](../modules/TaskAgentReadinessBadge.md) | — |
