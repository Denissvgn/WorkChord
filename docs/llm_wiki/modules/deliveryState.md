# deliveryState Module

**Path:** `frontend/src/features/deliveryState.ts`

## Description

_Auto-generated from `frontend/src/features/deliveryState.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../types/task` | `Task`, `TaskDeliveryEvidence`, `TaskDisplayedState`, `TaskStatus` | Declaration | erased |
| `../utils/taskState` | `isStoppedState`, `stateOf` | — | compiler-dependent |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `DELIVERY_STATE_LABEL_KEY`, `DeliveryFacts`, `DeliveryState`, `deliveryStateOf`, `hasLiveClaim`, `reviewUnknown` |
| Constants | `DELIVERY_STATE_LABEL_KEY` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/features/deliveryState.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/deliveryState.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (14) |
| Outbound | `frontend` (2) |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [DeliveryFacts](../entities/DeliveryFacts.md) | Interface | 22 | — | The facts of a task read that decide the state. A read that lacks one proves nothing by its absence. |
| [DeliveryState](../entities/DeliveryState.md) | Type alias | 8 | <pre><code>&#39;savedPendingDelivery&#39; &#124; &#39;working&#39; &#124; &#39;implemented&#39; &#124; &#39;awaitingReview&#39; &#124; &#39;inReview&#39;&#10;    &#124; &#39;acceptedAwaitingMerge&#39; &#124; &#39;accepted&#39;</code></pre> | Where a task's work stands between a worker and verified closure. Every surface reads it from here, |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `hasLiveClaim` | `(task: Pick<DeliveryFacts, 'claimed_by' \| 'claim_expires_at'>, now: number = Date.now())` | — | An agent holds the task's claim and the claim has not run out. |
| `reviewUnknown` | `({ delivery_evidence: evidence }: Pick<DeliveryFacts, 'delivery_evidence'>)` | — | Whether the read says nothing about the review, so neither a pass nor the loss of one is known. |
| `deliveryStateOf` | `(task: DeliveryFacts, now: number = Date.now()) -> DeliveryState \| null` | — | The one state the current facts prove, or null when they prove none. Review is named only from a |
