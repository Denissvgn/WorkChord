# TaskReplacement

**Location:** `backend/app/models/task_replacement.py:13`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_replacement](../modules/models_task_replacement.md)

## Description

Link an original task to the one task that delivers its work instead.

A ``replacement`` disposition names a fresh task that does unattributable work
again from a clean base: only the replacement can be accepted, and only on its
own attributable contributions. A ``supersession`` names work that was already
closed or accepted when the disposition was recorded; it has no base commit and
need not cite an owner decision. Either way the original keeps its attempts,
artifacts and history and is never accepted independently.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `project_id` | `Mapped[int]` | `mapped_column(ForeignKey('projects.id', ondelete='CASCADE'), nullable=False)` | — |
| `original_task_id` | `Mapped[int]` | `mapped_column(ForeignKey('tasks.id', ondelete='RESTRICT'), nullable=False)` | — |
| `replacement_task_id` | `Mapped[int]` | `mapped_column(ForeignKey('tasks.id', ondelete='RESTRICT'), nullable=False)` | — |
| `disposition` | `Mapped[str]` | `mapped_column(String(16), nullable=False, default='replacement', server_default='replacement')` | — |
| `reason` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `owner_decision` | `Mapped[str \| None]` | `mapped_column(Text)` | — |
| `base_commit_url` | `Mapped[str \| None]` | `mapped_column(String(1000))` | — |
| `carried_run_ids` | `Mapped[list]` | `mapped_column(JSON, nullable=False, default=list)` | — |
| `moved_dependencies` | `Mapped[list]` | `mapped_column(JSON, nullable=False, default=list)` | — |
| `moved_release_ids` | `Mapped[list]` | `mapped_column(JSON, nullable=False, default=list)` | — |
| `original_snapshot` | `Mapped[dict]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `review_policy` | `Mapped[dict]` | `mapped_column(JSON, nullable=False, default=dict)` | — |
| `decided_by_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='SET NULL'))` | — |
| `decided_by_actor_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_actors.id', ondelete='SET NULL'))` | — |
| `decided_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskReplacement (backend/app/models/task_replacement.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/delivery_dependency_service.py"]
    n4["backend/app/services/task_display_state.py"]
    n5["TaskReplacementService.record (backend/app/services/task_replacement_service.py)"]
    n6["TaskReplacementService.supersede (backend/app/services/task_replacement_service.py)"]
    n7["backend/tests/migrations/test_task_supersession_migration.py"]
    n8["test_authenticated_workload_reads (backend/tests/test_current_workload_transport.py)"]
    n9["test_iteration_samples_leave_out_what_was_not_measured (backend/tests/test_delivery_time_records.py)"]
    n10["test_a_replaced_original_names_that_key (backend/tests/test_github_reconciliation.py)"]
    n11["test_a_replaced_task_points_at_its_successor_and_its_own_pull_request (backend/tests/test_github_reconciliation.py)"]
    n12["test_manager_closes_once_and_releases_only_remaining_shared_hours (backend/tests/test_iteration_closure.py)"]
    n13["test_a_chain_of_replacements_that_does_not_end_is_refused (backend/tests/test_own_work_history.py)"]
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
    click n0 "../modules/models_task_replacement.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/delivery_dependency_service.md"
    click n4 "../modules/task_display_state.md"
    click n5 "../modules/task_replacement_service.md"
    click n6 "../modules/task_replacement_service.md"
    click n7 "../modules/test_task_supersession_migration.md"
    click n8 "../modules/test_current_workload_transport.md"
    click n9 "../modules/test_delivery_time_records.md"
    click n10 "../modules/test_github_reconciliation.md"
    click n11 "../modules/test_github_reconciliation.md"
    click n12 "../modules/test_iteration_closure.md"
    click n13 "../modules/test_own_work_history.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_replacement](../modules/models_task_replacement.md) | 0 | `base_commit_url`, `carried_run_ids`, `decided_at`, `decided_by_actor_id`, `decided_by_principal_id`, `disposition`, `id`, `moved_dependencies`, `moved_release_ids`, `original_snapshot`, `original_task_id`, `owner_decision` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `delivery_dependency_service` | import | [delivery_dependency_service](../modules/delivery_dependency_service.md) | — |
| `task_display_state` | import | [task_display_state](../modules/task_display_state.md) | — |
| `TaskReplacementService.record` | call | [task_replacement_service](../modules/task_replacement_service.md) | 1 |
| `TaskReplacementService.supersede` | call | [task_replacement_service](../modules/task_replacement_service.md) | 1 |
| `test_task_supersession_migration` | import | [test_task_supersession_migration](../modules/test_task_supersession_migration.md) | — |
| `test_authenticated_workload_reads` | call | [test_current_workload_transport](../modules/test_current_workload_transport.md) | 1 |
| `test_iteration_samples_leave_out_what_was_not_measured` | call | [test_delivery_time_records](../modules/test_delivery_time_records.md) | 1 |
| `test_a_replaced_original_names_that_key` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
| `test_a_replaced_task_points_at_its_successor_and_its_own_pull_request` | call | [test_github_reconciliation](../modules/test_github_reconciliation.md) | 1 |
| `test_manager_closes_once_and_releases_only_remaining_shared_hours` | call | [test_iteration_closure](../modules/test_iteration_closure.md) | 1 |
| `test_a_chain_of_replacements_that_does_not_end_is_refused` | call | [test_own_work_history](../modules/test_own_work_history.md) | 1 |

> References: showing 12 of 16 logical references; 4 omitted by the 12-row generated summary limit.
