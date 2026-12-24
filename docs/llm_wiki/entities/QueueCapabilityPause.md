# _QueueCapabilityPause

**Location:** `backend/app/cli/iteration_coordinator.py:369`
**Kind:** Class
**Bases:** `Pause`
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

## Description

_Auto-generated from `_QueueCapabilityPause` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(role, contact, missing, *, other_contract_available)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_QueueCapabilityPause (backend/app/cli/iteration_coordinator.py)"]
    n1["Pause (backend/app/cli/iteration_coordinator.py)"]
    n2["_candidate (backend/app/cli/iteration_coordinator.py)"]
    n3["_PollEvidence.finalize_queue_holds (backend/app/cli/iteration_coordinator.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Pause` | [iteration_coordinator](../modules/iteration_coordinator.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_candidate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_PollEvidence.finalize_queue_holds` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
