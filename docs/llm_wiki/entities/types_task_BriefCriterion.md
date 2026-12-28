# BriefCriterion

**Location:** `frontend/src/types/task.ts:570`
**Kind:** Interface
**Bases:** —
**Module:** [types_task](../modules/types_task.md)

## Description

_Auto-generated from `BriefCriterion` in `frontend/src/types/task.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `string` | Yes | — | — |
| `revision` | `number` | Yes | — | — |
| `text` | `string` | Yes | — | — |
| `verification` | `string` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["BriefCriterion (frontend/src/types/task.ts)"]
    n1["frontend/src/components/tasks/AcceptedCriteria.test.tsx"]
    n2["AcceptedCriteria (frontend/src/components/tasks/AcceptedCriteria.tsx)"]
    n3["completedProgress (frontend/src/components/tasks/closedAcceptance.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/types_task.md"
    click n1 "../modules/AcceptedCriteria.test.md"
    click n2 "../modules/AcceptedCriteria.md"
    click n3 "../modules/closedAcceptance.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_task](../modules/types_task.md) | 0 | `id`, `revision`, `text`, `verification` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `AcceptedCriteria.test` | import | [AcceptedCriteria.test](../modules/AcceptedCriteria.test.md) | — |
| `AcceptedCriteria` | type_reference | [AcceptedCriteria](../modules/AcceptedCriteria.md) | — |
| `completedProgress` | type_reference | [closedAcceptance](../modules/closedAcceptance.md) | — |
