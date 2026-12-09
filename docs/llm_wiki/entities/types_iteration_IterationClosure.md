# IterationClosure

**Location:** `frontend/src/types/iteration.ts:97`
**Kind:** Interface
**Bases:** —
**Module:** [types_iteration](../modules/types_iteration.md)

## Description

_Auto-generated from `IterationClosure` in `frontend/src/types/iteration.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `revision` | `number` | Yes | — | — |
| `can_manage` | `boolean` | Yes | — | — |
| `blocking_tasks` | `Record<string, number>` | Yes | — | — |
| `closed_on` | `string \| null` | Yes | — | — |
| `released_hours` | `number \| null` | Yes | — | — |
| `released_hours_by_row` | `ReleasedHoursRow[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationClosure (frontend/src/types/iteration.ts)"]
    n1["PlanIterationCheckpoint (frontend/src/components/planning/PlanIterationCheckpoint.tsx)"]
    n2["frontend/src/services/iterationService.ts"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_iteration.md"
    click n1 "../modules/PlanIterationCheckpoint.md"
    click n2 "../modules/iterationService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_iteration](../modules/types_iteration.md) | 0 | `blocking_tasks`, `can_manage`, `closed_on`, `released_hours`, `released_hours_by_row`, `revision` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `PlanIterationCheckpoint` | type_reference | [PlanIterationCheckpoint](../modules/PlanIterationCheckpoint.md) | — |
| `iterationService` | import | [iterationService](../modules/iterationService.md) | — |
