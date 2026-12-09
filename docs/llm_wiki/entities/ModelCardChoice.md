# ModelCardChoice

**Location:** `frontend/src/components/team/ModelCardsView.tsx:33`
**Kind:** Interface
**Bases:** —
**Module:** [ModelCardsView](../modules/ModelCardsView.md)

## Description

The model and agent a person picked in the view.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `card` | `ModelCard` | Yes | — | — |
| `catalogKey` | `string` | Yes | — | — |
| `binding` | `AgentModelBinding` | Yes | — | — |
| `actor` | `AgentActorRosterItem` | Yes | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ModelCardChoice (frontend/src/components/team/ModelCardsView.tsx)"]
    n1["frontend/src/components/tasks/TaskReassign.tsx"]
    n2["ModelCardsView (frontend/src/components/team/ModelCardsView.tsx)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/ModelCardsView.md"
    click n1 "../modules/TaskReassign.md"
    click n2 "../modules/ModelCardsView.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [ModelCardsView](../modules/ModelCardsView.md) | 0 | `actor`, `binding`, `card`, `catalogKey` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskReassign` | import | [TaskReassign](../modules/TaskReassign.md) | — |
| `ModelCardsView` | type_reference | [ModelCardsView](../modules/ModelCardsView.md) | — |
