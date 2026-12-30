# DeliveryObservation

**Location:** `backend/app/models/delivery_observation.py:16`
**Kind:** Class
**Bases:** `Base`
**Module:** [delivery_observation](../modules/delivery_observation.md)

## Description

Retain delivery identity and scope independently of later hierarchy edits.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `original_task_id` | `Mapped[int]` | `mapped_column(Integer, nullable=False, index=True)` | — |
| `task_version` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `project_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('projects.id', ondelete='SET NULL'))` | — |
| `iteration_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('iterations.id', ondelete='SET NULL'))` | — |
| `original_project_id` | `Mapped[int \| None]` | `mapped_column(Integer)` | — |
| `original_iteration_id` | `Mapped[int \| None]` | `mapped_column(Integer)` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(32), nullable=False)` | — |
| `source` | `Mapped[str]` | `mapped_column(String(32), nullable=False)` | — |
| `observed_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DeliveryObservation (backend/app/models/delivery_observation.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/task_acceptance.py"]
    n4["backend/app/services/delivery_metrics_service.py"]
    n5["backend/app/services/execution_usage_service.py"]
    n6["report_store (backend/tests/test_analytics_scopes.py)"]
    n7["test_deleted_iteration_history_does_not_become_backlog (backend/tests/test_analytics_scopes.py)"]
    n8["test_pre_window_seeds_keep_scope_boundaries_and_unknown_histories (backend/tests/test_delivery_metrics.py)"]
    n9["backend/tests/test_delivery_time_routes.py"]
    n10["backend/tests/test_task_postponement.py"]
    n11["backend/tests/test_task_replacement.py"]
    n12["backend/tests/test_task_supersession.py"]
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
    click n0 "../modules/delivery_observation.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/task_acceptance.md"
    click n4 "../modules/delivery_metrics_service.md"
    click n5 "../modules/execution_usage_service.md"
    click n6 "../modules/test_analytics_scopes.md"
    click n7 "../modules/test_analytics_scopes.md"
    click n8 "../modules/test_delivery_metrics.md"
    click n9 "../modules/test_delivery_time_routes.md"
    click n10 "../modules/test_task_postponement.md"
    click n11 "../modules/test_task_replacement.md"
    click n12 "../modules/test_task_supersession.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_observation](../modules/delivery_observation.md) | 0 | `id`, `iteration_id`, `kind`, `observed_at`, `original_iteration_id`, `original_project_id`, `original_task_id`, `project_id`, `source`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `task_acceptance` | import | [task_acceptance](../modules/task_acceptance.md) | — |
| `delivery_metrics_service` | import | [delivery_metrics_service](../modules/delivery_metrics_service.md) | — |
| `execution_usage_service` | import | [execution_usage_service](../modules/execution_usage_service.md) | — |
| `report_store` | call | [test_analytics_scopes](../modules/test_analytics_scopes.md) | 1 |
| `test_deleted_iteration_history_does_not_become_backlog` | call | [test_analytics_scopes](../modules/test_analytics_scopes.md) | 1 |
| `test_pre_window_seeds_keep_scope_boundaries_and_unknown_histories` | call | [test_delivery_metrics](../modules/test_delivery_metrics.md) | 3 |
| `test_delivery_time_routes` | import | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | — |
| `test_task_postponement` | import | [test_task_postponement](../modules/test_task_postponement.md) | — |
| `test_task_replacement` | import | [test_task_replacement](../modules/test_task_replacement.md) | — |
| `test_task_supersession` | import | [test_task_supersession](../modules/test_task_supersession.md) | — |
