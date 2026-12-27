# TaskActionAvailability

**Location:** `frontend/src/types/task.ts:813`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `TaskActionAvailability` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `action` | `string` | Yes | — | — |
| `allowed` | `boolean` | Yes | — | — |
| `blockers` | `{ code: string; message: string; next_step?: RefusalNextStep \| null; root_blocker?: RootBlocker \| null }[]` | Yes | — | — |
| `holds_for_merge` | `boolean` | No | — | — |
| `merge_hold` | `TaskMergeHold \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskActionAvailability (frontend/src/types/task.ts)"]
    n1["TaskOwnerAcceptance (frontend/src/components/tasks/TaskOwnerAcceptance.tsx)"]
    n2["frontend/src/components/tasks/TaskOwnWork.test.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/TaskOwnerAcceptance.md"
    click n2 "../modules/TaskOwnWork.test.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `action`, `allowed`, `blockers`, `holds_for_merge`, `merge_hold` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskOwnerAcceptance` | type_reference | [TaskOwnerAcceptance](../modules/TaskOwnerAcceptance.md) | — |
| `TaskOwnWork.test` | import | [TaskOwnWork.test](../modules/TaskOwnWork.test.md) | — |
