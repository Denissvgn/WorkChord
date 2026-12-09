# IterationModelTargetUpdate

**Location:** `frontend/src/types/quota.ts:107`
**Kind:** Interface
**Bases:** —
**Module:** [quota](../modules/quota.md)

## Description

_Auto-generated from `IterationModelTargetUpdate` in `frontend/src/types/quota.ts`._

## Attributes

| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `target_utilization_percent` | `number \| null` | Yes | — | — |
| `account_id` | `number` | No | — | — |
| `expected_revision` | `number` | No | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IterationModelTargetUpdate (frontend/src/types/quota.ts)"]
    n1["frontend/src/services/iterationService.ts"]
    n1 --> n0
    click n0 "../modules/quota.md"
    click n1 "../modules/iterationService.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota](../modules/quota.md) | 0 | `account_id`, `expected_revision`, `target_utilization_percent` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `iterationService` | import | [iterationService](../modules/iterationService.md) | — |
