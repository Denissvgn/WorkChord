# RoutingReviewer

**Location:** `backend/app/schemas/task_routing.py:36`
**Kind:** Pydantic model
**Bases:** `RoutingRung`
**Module:** [task_routing](../modules/task_routing.md)

## Description

The model that reviews the task's result, and optionally the reviewer profile to dispatch.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `profile_id` | `int \| None` | `profile_id` | No | Yes | `None` | ge=1 | — | Reviewer profile passed as reviewer_profile_id at dispatch. |
| `instructions` | `str` | `instructions` | No | No | `''` | max_length=2000 | — | What the review checks, for example each criterion against its evidence. |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoutingReviewer (backend/app/schemas/task_routing.py)"]
    n1["RoutingRung (backend/app/schemas/task_routing.py)"]
    n2["_rung_from (backend/app/services/task_routing_service.py)"]
    n3["routed_task_workspace (backend/tests/test_iteration_coordinator.py)"]
    n4["test_plan_changes_of_the_service_move_the_revision_a_task_reports (backend/tests/test_iteration_coordinator.py)"]
    n5["test_a_merged_profile_is_refused_as_a_reviewer (backend/tests/test_profile_merge.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/task_routing.md"
    click n1 "../modules/task_routing.md"
    click n2 "../modules/task_routing_service.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_iteration_coordinator.md"
    click n5 "../modules/test_profile_merge.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_routing](../modules/task_routing.md) | 0 | `instructions`, `profile_id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RoutingRung` | [task_routing](../modules/task_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_rung_from` | call | [task_routing_service](../modules/task_routing_service.md) | 1 |
| `routed_task_workspace` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_plan_changes_of_the_service_move_the_revision_a_task_reports` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_a_merged_profile_is_refused_as_a_reviewer` | call | [test_profile_merge](../modules/test_profile_merge.md) | 2 |
