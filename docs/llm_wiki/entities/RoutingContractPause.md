# _RoutingContractPause

**Location:** `backend/app/cli/iteration_coordinator.py:359`
**Kind:** Class
**Bases:** `Pause`
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

## Description

_Auto-generated from `_RoutingContractPause` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(corrective_action, contact)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_RoutingContractPause (backend/app/cli/iteration_coordinator.py)"]
    n1["Pause (backend/app/cli/iteration_coordinator.py)"]
    n2["_PMCapabilityContractPause (backend/app/cli/iteration_coordinator.py)"]
    n3["_validate_pm_capabilities (backend/app/cli/iteration_coordinator.py)"]
    n4["select (backend/app/cli/iteration_coordinator.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
    click n4 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Pause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_PMCapabilityContractPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_validate_pm_capabilities` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `select` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 5 |
