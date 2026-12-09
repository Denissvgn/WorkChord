# TaskApproval

**Location:** `backend/app/models/task_approval.py:29`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_approval](../modules/models_task_approval.md)

## Description

_Auto-generated from `TaskApproval` in `backend/app/models/task_approval.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `task_id` | `Mapped[int]` | `mapped_column(ForeignKey('tasks.id', ondelete='CASCADE'), index=True)` | — |
| `approver_name` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `approver_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `approved_on` | `Mapped[date]` | `mapped_column(Date, nullable=False)` | — |
| `task_version` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `brief_revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `artifact_revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `note` | `Mapped[str \| None]` | `mapped_column(Text, nullable=True)` | — |
| `reason` | `Mapped[str]` | `mapped_column(Text, nullable=False)` | — |
| `recorded_by_kind` | `Mapped[str]` | `mapped_column(String(16), nullable=False)` | — |
| `recorded_by_principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `recorded_by_actor_id` | `Mapped[int \| None]` | `mapped_column(Integer, nullable=True)` | — |
| `recorded_by_name` | `Mapped[str \| None]` | `mapped_column(String(255), nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskApproval (backend/app/models/task_approval.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["TaskApprovalService._record (backend/app/services/task_approval_service.py)"]
    n4["backend/tests/migrations/test_task_approvals_migration.py"]
    n5["backend/tests/test_task_approvals.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/models_task_approval.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/task_approval_service.md"
    click n4 "../modules/test_task_approvals_migration.md"
    click n5 "../modules/test_task_approvals.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_approval](../modules/models_task_approval.md) | 0 | `approved_on`, `approver_name`, `approver_principal_id`, `artifact_revision`, `brief_revision`, `created_at`, `id`, `note`, `reason`, `recorded_by_actor_id`, `recorded_by_kind`, `recorded_by_name` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `TaskApprovalService._record` | call | [task_approval_service](../modules/task_approval_service.md) | 1 |
| `test_task_approvals_migration` | import | [test_task_approvals_migration](../modules/test_task_approvals_migration.md) | — |
| `test_task_approvals` | import | [test_task_approvals](../modules/test_task_approvals.md) | — |
