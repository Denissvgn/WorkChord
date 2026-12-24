# deliveryEvidence Module

**Path:** `frontend/src/test/fixtures/deliveryEvidence.ts`

## Description

_Auto-generated from `frontend/src/test/fixtures/deliveryEvidence.ts`._

## Imports

| Source | Symbols | Type-only | Runtime emission |
|--------|---------|-----------|------------------|
| `../../types/task` | `TaskDeliveryEvidence` | Declaration | erased |

## Module Signals

| Signal | Values |
|--------|--------|
| Exports | `deliveryEvidence` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
This graph shows full source coupling. Type dependencies can be erased; compiler-dependent cycle groups are runtime candidates, not confirmed initialization cycles.

```mermaid
flowchart LR
    n0["frontend"]
    n1["frontend/src/test/fixtures/deliveryEvidence.ts"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/deliveryEvidence.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `frontend` (15) |
| Outbound | `frontend` (1) |

> All 16 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Kind | Line | Bases / Target | Description |
|-------|------|------|----------------|-------------|
| [ReviewState](../entities/ReviewState.md) | Type alias | 3 | `TaskDeliveryEvidence['review']['state']` | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `deliveryEvidence` | `(state: ReviewState, { review, ...overrides }: Partial<Omit<TaskDeliveryEvidence, 'review'>> & { review?: Partial<TaskDeliveryEvidence['review']> } = {}) -> TaskDeliveryEvidence` | — | Review and delivery evidence of work a run submitted, with nothing known beyond the named review state. |
