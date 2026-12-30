# _CapacityPause

**Location:** `backend/app/cli/iteration_coordinator.py:408`
**Kind:** Class
**Bases:** `Pause`
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

## Description

Stop selection for this poll when capacity is blocked or cannot be verified.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reason, role, contact, codes = ())` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_CapacityPause (backend/app/cli/iteration_coordinator.py)"]
    n1["Pause (backend/app/cli/iteration_coordinator.py)"]
    n2["_PlanQuotaReadPause (backend/app/cli/iteration_coordinator.py)"]
    n3["_candidate (backend/app/cli/iteration_coordinator.py)"]
    n4["_check_routing_preview (backend/app/cli/iteration_coordinator.py)"]
    n5["_expired_capacity_holds (backend/app/cli/iteration_coordinator.py)"]
    n6["_feasibility_hold (backend/app/cli/iteration_coordinator.py)"]
    n7["_plan_quota_hold (backend/app/cli/iteration_coordinator.py)"]
    n8["NewAttempt._quota (backend/app/cli/iteration_recovery.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
    click n4 "../modules/iteration_coordinator.md"
    click n5 "../modules/iteration_coordinator.md"
    click n6 "../modules/iteration_coordinator.md"
    click n7 "../modules/iteration_coordinator.md"
    click n8 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Pause` | [iteration_coordinator](../modules/iteration_coordinator.md) |
| Subclass | `_PlanQuotaReadPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_candidate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 2 |
| `_check_routing_preview` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_expired_capacity_holds` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_feasibility_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 2 |
| `_plan_quota_hold` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `NewAttempt._quota` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
