# TaskStateChip

**Location:** `frontend/src/components/tasks/taskStateChip.ts:8`
**Kind:** Type alias
**Bases:** —
**Module:** [taskStateChip](../modules/taskStateChip.md)
**Target:**

```typescript
| { kind: 'blocked' }
    | { kind: 'needsDefinition'; taskId: number; reasons: DefinitionReason[] }
    | { kind: 'waits'; count: number }
    | { kind: 'ready' }
    | { kind: DeliveryState }
    | { kind: 'prerequisiteAcceptanceChanged'; count: number }
```

## Description

The one state a row names, chosen by priority: Blocked, Prerequisite acceptance changed, Needs definition, Waits for n,
Ready to start, then where the work stands (see `DeliveryState`). Closed work names only its acceptance.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskStateChip (frontend/src/components/tasks/taskStateChip.ts)"]
    n1["frontend/src/components/tasks/TaskRow.tsx"]
    n2["TaskStateChipBadge (frontend/src/components/tasks/taskRowParts.tsx)"]
    n3["taskStateChip (frontend/src/components/tasks/taskStateChip.ts)"]
    n4["frontend/src/pages/MyWorkPage.tsx"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/taskStateChip.md"
    click n1 "../modules/TaskRow.md"
    click n2 "../modules/taskRowParts.md"
    click n3 "../modules/taskStateChip.md"
    click n4 "../modules/MyWorkPage.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [taskStateChip](../modules/taskStateChip.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskRow` | import | [TaskRow](../modules/TaskRow.md) | — |
| `TaskStateChipBadge` | type_reference | [taskRowParts](../modules/taskRowParts.md) | — |
| `taskStateChip` | type_reference | [taskStateChip](../modules/taskStateChip.md) | — |
| `MyWorkPage` | import | [MyWorkPage](../modules/MyWorkPage.md) | — |
