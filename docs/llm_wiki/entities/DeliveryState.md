# DeliveryState

**Location:** `frontend/src/features/deliveryState.ts:8`
**Kind:** Type alias
**Bases:** —
**Module:** [deliveryState](../modules/deliveryState.md)
**Target:**

```typescript
'savedPendingDelivery' | 'working' | 'implemented' | 'awaitingReview' | 'inReview'
    | 'acceptedAwaitingMerge' | 'accepted'
```

## Description

Where a task's work stands between a worker and verified closure. Every surface reads it from here,
so a list row, a board card, the task panel, My Work, a project tree and the Gantt cannot disagree.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryState (frontend/src/features/deliveryState.ts)"]
    n1["frontend/src/components/tasks/TaskAgentReadinessBadge.tsx"]
    n2["frontend/src/components/tasks/taskStateChip.ts"]
    n3["frontend/src/features/agentDispatch.ts"]
    n4["deliveryStateOf (frontend/src/features/deliveryState.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/deliveryState.md"
    click n1 "../modules/TaskAgentReadinessBadge.md"
    click n2 "../modules/taskStateChip.md"
    click n3 "../modules/agentDispatch.md"
    click n4 "../modules/deliveryState.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [deliveryState](../modules/deliveryState.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskAgentReadinessBadge` | import | [TaskAgentReadinessBadge](../modules/TaskAgentReadinessBadge.md) | — |
| `taskStateChip` | import | [taskStateChip](../modules/taskStateChip.md) | — |
| `agentDispatch` | import | [agentDispatch](../modules/agentDispatch.md) | — |
| `deliveryStateOf` | type_reference | [deliveryState](../modules/deliveryState.md) | — |
