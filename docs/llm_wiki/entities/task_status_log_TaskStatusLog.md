# TaskStatusLog

**Location:** `backend/app/models/task_status_log.py:15`
**Kind:** Class
**Bases:** `Base`
**Module:** [task_status_log](../modules/task_status_log.md)

## Description

Audit log for task status changes.

Records all status transitions with timestamp, reason, and affected tasks.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True, autoincrement=True)` | — |
| `task_id` | `Mapped[int]` | `mapped_column(Integer, ForeignKey('tasks.id', ondelete='CASCADE'), nullable=False)` | — |
| `from_status` | `Mapped[str]` | `mapped_column(String(50), nullable=False)` | — |
| `to_status` | `Mapped[str]` | `mapped_column(String(50), nullable=False)` | — |
| `changed_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `reason` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `triggered_by` | `Mapped[str]` | `mapped_column(String(50), default='user', nullable=False)` | — |
| `affected_task_ids` | `Mapped[Optional[str]]` | `mapped_column(Text, nullable=True)` | — |
| `task` | `Mapped['Task']` | `relationship('Task', back_populates='status_logs')` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskStatusLog (backend/app/models/task_status_log.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/task.py"]
    n4["TaskDomainService._hold_for_merge (backend/app/services/task_domain_service.py)"]
    n5["TaskDomainService.command (backend/app/services/task_domain_service.py)"]
    n6["TaskStatusService._apply_transition (backend/app/services/task_status_service.py)"]
    n7["backend/app/services/task_timeline_service.py"]
    n8["backend/tests/database/test_github_closure_concurrency.py"]
    n9["backend/tests/migrations/test_task_postponement_migration.py"]
    n10["backend/tests/test_delivery_merge_gate.py"]
    n11["backend/tests/test_delivery_prerequisite_tools.py"]
    n12["backend/tests/test_effective_deferral.py"]
    n13["test_current_workload_excludes_finished_work_and_preserves_delivery (backend/tests/test_planning_read_models.py)"]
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
    click n0 "../modules/task_status_log.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/models_task.md"
    click n4 "../modules/task_domain_service.md"
    click n5 "../modules/task_domain_service.md"
    click n6 "../modules/task_status_service.md"
    click n7 "../modules/task_timeline_service.md"
    click n8 "../modules/test_github_closure_concurrency.md"
    click n9 "../modules/test_task_postponement_migration.md"
    click n10 "../modules/test_delivery_merge_gate.md"
    click n11 "../modules/test_delivery_prerequisite_tools.md"
    click n12 "../modules/test_effective_deferral.md"
    click n13 "../modules/test_planning_read_models.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_status_log](../modules/task_status_log.md) | 0 | `affected_task_ids`, `changed_at`, `from_status`, `id`, `reason`, `task`, `task_id`, `to_status`, `triggered_by` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `task` | import | [models_task](../modules/models_task.md) | — |
| `TaskDomainService._hold_for_merge` | call | [task_domain_service](../modules/task_domain_service.md) | 1 |
| `TaskDomainService.command` | call | [task_domain_service](../modules/task_domain_service.md) | 1 |
| `TaskStatusService._apply_transition` | call | [task_status_service](../modules/task_status_service.md) | 1 |
| `task_timeline_service` | import | [task_timeline_service](../modules/task_timeline_service.md) | — |
| `test_github_closure_concurrency` | import | [test_github_closure_concurrency](../modules/test_github_closure_concurrency.md) | — |
| `test_task_postponement_migration` | import | [test_task_postponement_migration](../modules/test_task_postponement_migration.md) | — |
| `test_delivery_merge_gate` | import | [test_delivery_merge_gate](../modules/test_delivery_merge_gate.md) | — |
| `test_delivery_prerequisite_tools` | import | [test_delivery_prerequisite_tools](../modules/test_delivery_prerequisite_tools.md) | — |
| `test_effective_deferral` | import | [test_effective_deferral](../modules/test_effective_deferral.md) | — |
| `test_current_workload_excludes_finished_work_and_preserves_delivery` | call | [test_planning_read_models](../modules/test_planning_read_models.md) | 1 |

> References: showing 12 of 15 logical references; 3 omitted by the 12-row generated summary limit.
