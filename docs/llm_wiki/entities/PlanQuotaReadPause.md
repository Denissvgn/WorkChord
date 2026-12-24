# _PlanQuotaReadPause

**Location:** `backend/app/cli/iteration_coordinator.py:441`
**Kind:** Class
**Bases:** `_CapacityPause`
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

## Description

_Auto-generated from `_PlanQuotaReadPause` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reason = 'check_plan_quota_source', contact = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_PlanQuotaReadPause (backend/app/cli/iteration_coordinator.py)"]
    n1["_CapacityPause (backend/app/cli/iteration_coordinator.py)"]
    n2["_read_planning_readiness (backend/app/cli/iteration_coordinator.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `_CapacityPause` | [iteration_coordinator](../modules/iteration_coordinator.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_read_planning_readiness` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 3 |
