# ClosingAction

**Location:** `frontend/src/components/tasks/TaskApprovalsPanel.tsx:19`
**Kind:** Type alias
**Bases:** —
**Module:** [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md)
**Target:**

```typescript
'accept_as_owner' | 'accept' | 'finish' | 'unavailable'
```

## Description

What closes the task in its present state: the owner acceptance, an ordinary Accept, finishing the work first, or nothing this person can use now.

## Attributes

*See the alias definition for its member types.*

## Methods

*See the alias definition for callable and member types.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ClosingAction (frontend/src/components/tasks/TaskApprovalsPanel.tsx)"]
    n1["TaskApprovalsPanel (frontend/src/components/tasks/TaskApprovalsPanel.tsx)"]
    n2["frontend/src/components/tasks/TaskWorkPanel.tsx"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/TaskApprovalsPanel.md"
    click n1 "../modules/TaskApprovalsPanel.md"
    click n2 "../modules/TaskWorkPanel.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) | 0 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskApprovalsPanel` | type_reference | [TaskApprovalsPanel](../modules/TaskApprovalsPanel.md) | — |
| `TaskWorkPanel` | import | [TaskWorkPanel](../modules/TaskWorkPanel.md) | — |
