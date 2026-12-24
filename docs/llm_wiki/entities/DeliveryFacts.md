# DeliveryFacts

**Location:** `frontend/src/features/deliveryState.ts:22`
**Kind:** Interface
**Bases:** —
**Module:** [deliveryState](../modules/deliveryState.md)

## Description

The facts of a task read that decide the state. A read that lacks one proves nothing by its absence.

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `status` | `TaskStatus` | Yes | — | — |
| `displayed_state` | `TaskDisplayedState` | No | — | — |
| `claimed_by` | `Task['claimed_by']` | No | — | — |
| `claim_expires_at` | `string \| null` | No | — | — |
| `retained_work` | `Task['retained_work']` | No | — | — |
| `agent_working` | `boolean \| null` | No | — | — |
| `accepted_awaiting_merge` | `boolean` | No | — | — |
| `delivery_evidence` | `TaskDeliveryEvidence \| null` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryFacts (frontend/src/features/deliveryState.ts)"]
    n1["agentRowValues (frontend/src/components/tasks/useAgentRowFacts.ts)"]
    n2["taskAgentDispatchState (frontend/src/features/agentDispatch.ts)"]
    n3["frontend/src/features/deliveryState.test.ts"]
    n4["deliveryStateOf (frontend/src/features/deliveryState.ts)"]
    n5["hasLiveClaim (frontend/src/features/deliveryState.ts)"]
    n6["reviewUnknown (frontend/src/features/deliveryState.ts)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/deliveryState.md"
    click n1 "../modules/useAgentRowFacts.md"
    click n2 "../modules/agentDispatch.md"
    click n3 "../modules/deliveryState.test.md"
    click n4 "../modules/deliveryState.md"
    click n5 "../modules/deliveryState.md"
    click n6 "../modules/deliveryState.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [deliveryState](../modules/deliveryState.md) | 0 | `accepted_awaiting_merge`, `agent_working`, `claim_expires_at`, `claimed_by`, `delivery_evidence`, `displayed_state`, `retained_work`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `agentRowValues` | type_reference | [useAgentRowFacts](../modules/useAgentRowFacts.md) | — |
| `taskAgentDispatchState` | type_reference | [agentDispatch](../modules/agentDispatch.md) | — |
| `deliveryState.test` | import | [deliveryState.test](../modules/deliveryState.test.md) | — |
| `deliveryStateOf` | type_reference | [deliveryState](../modules/deliveryState.md) | — |
| `hasLiveClaim` | type_reference | [deliveryState](../modules/deliveryState.md) | — |
| `reviewUnknown` | type_reference | [deliveryState](../modules/deliveryState.md) | — |
