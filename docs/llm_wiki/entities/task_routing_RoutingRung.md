# RoutingRung

**Location:** `backend/app/schemas/task_routing.py:17`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [task_routing](../modules/task_routing.md)

## Description

One model catalog entry that may execute the task.

## Model Configuration

| Setting | Value | Source |
|---------|-------|--------|
| `extra` | `'forbid'` | model_config |

## Validators

| Method | Scope | Fields | Mode | Options |
|--------|-------|--------|------|---------|
| `canonical_key` | field | catalog_key | after | — |

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `catalog_key` | `str` | `catalog_key` | Yes | No | — | max_length=120; min_length=1 | — | Key of a model catalog entry. |
| `harness` | `str` | `harness` | No | No | `''` | max_length=120 | — | Where the model runs, for people, such as an agent client name. |
| `effort` | `str \| None` | `effort` | No | Yes | `None` | max_length=20 | — | Filled by the server from the catalog entry. |
| `publisher_key` | `str \| None` | `publisher_key` | No | Yes | `None` | max_length=120 | — | Filled by the server from the catalog entry. |
| `configured_model_alias` | `str \| None` | `configured_model_alias` | No | Yes | `None` | max_length=255 | — | Filled by the server from the catalog entry. |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `canonical_key` | `(value: str) -> str` | `@field_validator('catalog_key')`, `@classmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RoutingRung (backend/app/schemas/task_routing.py)"]
    n1["BaseModel"]
    n2["RoutingReviewer (backend/app/schemas/task_routing.py)"]
    n3["_choose_first_rung (backend/app/services/task_routing_service.py)"]
    n4["_Facts.executing (backend/app/services/task_routing_service.py)"]
    n5["_rung_from (backend/app/services/task_routing_service.py)"]
    n6["routed_task_workspace (backend/tests/test_iteration_coordinator.py)"]
    n7["test_plan_changes_of_the_service_move_the_revision_a_task_reports (backend/tests/test_iteration_coordinator.py)"]
    n8["test_open_pr_rework_follows_effective_policy (backend/tests/test_review_provenance_transports.py)"]
    n9["test_two_provider_merges_follow_independent_agent_acceptance (backend/tests/test_strict_delivery_evidence.py)"]
    n10["test_authenticated_shadow_handback (backend/tests/test_supervised_shadow_rework.py)"]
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
    click n0 "../modules/task_routing.md"
    click n2 "../modules/task_routing.md"
    click n3 "../modules/task_routing_service.md"
    click n4 "../modules/task_routing_service.md"
    click n5 "../modules/task_routing_service.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_iteration_coordinator.md"
    click n8 "../modules/test_review_provenance_transports.md"
    click n9 "../modules/test_strict_delivery_evidence.md"
    click n10 "../modules/test_supervised_shadow_rework.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_routing](../modules/task_routing.md) | 1 | `catalog_key`, `configured_model_alias`, `effort`, `harness`, `publisher_key` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |
| Subclass | `RoutingReviewer` | [task_routing](../modules/task_routing.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_choose_first_rung` | type_reference | [task_routing_service](../modules/task_routing_service.md) | — |
| `_Facts.executing` | type_reference | [task_routing_service](../modules/task_routing_service.md) | — |
| `_rung_from` | call | [task_routing_service](../modules/task_routing_service.md) | 1 |
| `routed_task_workspace` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_plan_changes_of_the_service_move_the_revision_a_task_reports` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_open_pr_rework_follows_effective_policy` | call | [test_review_provenance_transports](../modules/test_review_provenance_transports.md) | 1 |
| `test_two_provider_merges_follow_independent_agent_acceptance` | call | [test_strict_delivery_evidence](../modules/test_strict_delivery_evidence.md) | 1 |
| `test_authenticated_shadow_handback` | call | [test_supervised_shadow_rework](../modules/test_supervised_shadow_rework.md) | 1 |
