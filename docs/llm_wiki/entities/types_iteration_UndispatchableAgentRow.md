# UndispatchableAgentRow

**Location:** `frontend/src/types/iteration.ts:163`
**Kind:** Interface
**Bases:** —
**Module:** [types_iteration](../modules/types_iteration.md)

## Description

_Auto-generated from `UndispatchableAgentRow` in `frontend/src/types/iteration.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `team_member_id` | `number` | Yes | — | — |
| `row_name` | `string` | Yes | — | — |
| `profile_id` | `number` | Yes | — | — |
| `profile_name` | `string \| null` | No | — | — |
| `reason` | `UndispatchableReason` | Yes | — | — |
| `open_task_count` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["UndispatchableAgentRow (frontend/src/types/iteration.ts)"]
    n1["CapacitySection (frontend/src/components/capacity/CapacitySection.tsx)"]
    n2["UndispatchableAgentRows (frontend/src/components/capacity/UndispatchableAgentRows.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/types_iteration.md"
    click n1 "../modules/CapacitySection.md"
    click n2 "../modules/UndispatchableAgentRows.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [types_iteration](../modules/types_iteration.md) | 0 | `open_task_count`, `profile_id`, `profile_name`, `reason`, `row_name`, `team_member_id` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `CapacitySection` | type_reference | [CapacitySection](../modules/CapacitySection.md) | — |
| `UndispatchableAgentRows` | type_reference | [UndispatchableAgentRows](../modules/UndispatchableAgentRows.md) | — |
