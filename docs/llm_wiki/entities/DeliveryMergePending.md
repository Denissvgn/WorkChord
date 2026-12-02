# DeliveryMergePending

**Location:** `backend/app/services/delivery_merge_gate.py:56`
**Kind:** Class
**Bases:** `PlanningConflict`
**Module:** [delivery_merge_gate](../modules/delivery_merge_gate.md)

## Description

Acceptance refused because the delivery pull request is not verified as merged.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(hold: dict[str, Any])` | — | — |
| `detail` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryMergePending (backend/app/services/delivery_merge_gate.py)"]
    n1["PlanningConflict (backend/app/commands.py)"]
    n2["require_merged_delivery (backend/app/services/delivery_merge_gate.py)"]
    n3["backend/app/services/task_bulk_operation_service.py"]
    n4["backend/app/services/task_domain_service.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/delivery_merge_gate.md"
    click n1 "../modules/commands.md"
    click n2 "../modules/delivery_merge_gate.md"
    click n3 "../modules/task_bulk_operation_service.md"
    click n4 "../modules/task_domain_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_merge_gate](../modules/delivery_merge_gate.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `PlanningConflict` | [commands](../modules/commands.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `require_merged_delivery` | call | [delivery_merge_gate](../modules/delivery_merge_gate.md) | 1 |
| `task_bulk_operation_service` | import | [task_bulk_operation_service](../modules/task_bulk_operation_service.md) | — |
| `task_domain_service` | import | [task_domain_service](../modules/task_domain_service.md) | — |
