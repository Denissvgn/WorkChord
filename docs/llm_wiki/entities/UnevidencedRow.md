# UnevidencedRow

**Location:** `frontend/src/components/tasks/useTaskDeliveryFacts.ts:7`
**Kind:** Interface
**Bases:** —
**Module:** [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md)

## Description

A row of a view whose own read may carry no review evidence: a Gantt row or a pipeline card.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `id` | `number` | Yes | — | — |
| `status` | `TaskStatus` | Yes | — | — |
| `version` | `number` | No | — | — |
| `iteration_id` | `number \| null` | No | — | — |
| `accepted_awaiting_merge` | `boolean` | No | — | — |
| `delivery_evidence` | `TaskDeliveryEvidence \| null` | No | — | — |
| `children` | `UnevidencedRow[]` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["UnevidencedRow (frontend/src/components/tasks/useTaskDeliveryFacts.ts)"]
    n1["useListedDelivery (frontend/src/components/tasks/useTaskDeliveryFacts.ts)"]
    n1 --> n0
    click n0 "../modules/useTaskDeliveryFacts.md"
    click n1 "../modules/useTaskDeliveryFacts.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md) | 0 | `accepted_awaiting_merge`, `children`, `delivery_evidence`, `id`, `iteration_id`, `status`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `useListedDelivery` | type_reference | [useTaskDeliveryFacts](../modules/useTaskDeliveryFacts.md) | — |
