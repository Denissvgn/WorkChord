# DisplayedTask

**Location:** `frontend/src/components/tasks/useAgentRowFacts.ts:18`
**Kind:** Interface
**Bases:** —
**Module:** [useAgentRowFacts](../modules/useAgentRowFacts.md)

## Description

A row the page shows. A Reviewer is read for a submitted one only when its own read says nothing
about the review. `evidenceOnly` rules that read out: the row's evidence alone may name a reviewer,
because it comes from a list that is read once for all rows, or is not there to be believed.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `status` | `TaskStatus` | Yes | — | — |
| `delivery_evidence` | `TaskDeliveryEvidence \| null` | No | — | — |
| `evidenceOnly` | `boolean` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DisplayedTask (frontend/src/components/tasks/useAgentRowFacts.ts)"]
    n1["useAgentRowFacts (frontend/src/components/tasks/useAgentRowFacts.ts)"]
    n1 --> n0
    click n0 "../modules/useAgentRowFacts.md"
    click n1 "../modules/useAgentRowFacts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [useAgentRowFacts](../modules/useAgentRowFacts.md) | 0 | `delivery_evidence`, `evidenceOnly`, `id`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useAgentRowFacts` | type_reference | [useAgentRowFacts](../modules/useAgentRowFacts.md) | — |
