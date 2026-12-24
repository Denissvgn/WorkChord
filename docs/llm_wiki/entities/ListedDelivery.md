# ListedDelivery

**Location:** `frontend/src/components/tasks/useTaskDeliveryFacts.ts:18`
**Kind:** Interface
**Bases:** —
**Module:** [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md)

## Description

What a surface knows about one row beyond its own read: the iteration list's row for it, and when the surface opened.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `row` | `Task \| null` | Yes | — | — |
| `openedAt` | `number` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ListedDelivery (frontend/src/components/tasks/useTaskDeliveryFacts.ts)"]
    n1["TaskAssigneeDisplay (frontend/src/components/tasks/TaskAssigneeDisplay.tsx)"]
    n2["useTaskAssigneeDisplay (frontend/src/components/tasks/useTaskAssigneeDisplay.ts)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/useTaskDeliveryFacts.md"
    click n1 "../modules/TaskAssigneeDisplay.md"
    click n2 "../modules/useTaskAssigneeDisplay.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md) | 0 | `openedAt`, `row` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskAssigneeDisplay` | type_reference | [TaskAssigneeDisplay](../modules/TaskAssigneeDisplay.md) | — |
| `useTaskAssigneeDisplay` | type_reference | [useTaskAssigneeDisplay](../modules/useTaskAssigneeDisplay.md) | — |
