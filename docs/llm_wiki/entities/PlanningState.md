# PlanningState

**Location:** `backend/app/models/capacity.py:12`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_capacity](../modules/models_capacity.md)

## Description

Lazy singleton used to serialize shared planning before iteration and task reservations. Each command reserves one revision; preview and failure roll back that reservation with domain changes. This is a coarse workspace serialization boundary, not a global scheduling optimizer.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False, default=0)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PlanningState (backend/app/models/capacity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/commands.py"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/services/allocation_removal.py"]
    n5["backend/app/services/capacity_service.py"]
    n6["backend/tests/test_capacity_adjustments.py"]
    n7["backend/tests/test_iteration_closure.py"]
    n8["backend/tests/test_iteration_date_move.py"]
    n9["backend/tests/test_live_attempt_updates.py"]
    n10["rows (backend/tests/test_lock_order.py)"]
    n11["test_the_real_sign_in_takes_exactly_the_locks_that_are_named (backend/tests/test_lock_order.py)"]
    n12["backend/tests/test_profile_capacity.py"]
    n13["backend/tests/test_rebaseline_reason_preview.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/models_capacity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/commands.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/allocation_removal.md"
    click n5 "../modules/capacity_service.md"
    click n6 "../modules/test_capacity_adjustments.md"
    click n7 "../modules/test_iteration_closure.md"
    click n8 "../modules/test_iteration_date_move.md"
    click n9 "../modules/test_live_attempt_updates.md"
    click n10 "../modules/test_lock_order.md"
    click n11 "../modules/test_lock_order.md"
    click n12 "../modules/test_profile_capacity.md"
    click n13 "../modules/test_rebaseline_reason_preview.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_capacity](../modules/models_capacity.md) | 0 | `id`, `revision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `commands` | import | [commands](../modules/commands.md) | — |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `allocation_removal` | import | [allocation_removal](../modules/allocation_removal.md) | — |
| `capacity_service` | import | [capacity_service](../modules/capacity_service.md) | — |
| `test_capacity_adjustments` | import | [test_capacity_adjustments](../modules/test_capacity_adjustments.md) | — |
| `test_iteration_closure` | import | [test_iteration_closure](../modules/test_iteration_closure.md) | — |
| `test_iteration_date_move` | import | [test_iteration_date_move](../modules/test_iteration_date_move.md) | — |
| `test_live_attempt_updates` | import | [test_live_attempt_updates](../modules/test_live_attempt_updates.md) | — |
| `rows` | call | [test_lock_order](../modules/test_lock_order.md) | 1 |
| `test_the_real_sign_in_takes_exactly_the_locks_that_are_named` | call | [test_lock_order](../modules/test_lock_order.md) | 1 |
| `test_profile_capacity` | import | [test_profile_capacity](../modules/test_profile_capacity.md) | — |
| `test_rebaseline_reason_preview` | import | [test_rebaseline_reason_preview](../modules/test_rebaseline_reason_preview.md) | — |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
