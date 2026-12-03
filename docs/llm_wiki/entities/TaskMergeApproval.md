# TaskMergeApproval

**Location:** `backend/app/models/task_merge_approval.py:20`
**Kind:** Class
**Bases:** `Base`
**Module:** [task_merge_approval](../modules/task_merge_approval.md)

## Description

_Auto-generated from `TaskMergeApproval` in `backend/app/models/task_merge_approval.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `task_id` | `Mapped[int]` | `mapped_column(ForeignKey('tasks.id', ondelete='CASCADE'), index=True)` | — |
| `assignment_id` | `Mapped[int]` | `mapped_column(ForeignKey('agent_task_assignments.id', ondelete='CASCADE'), index=True)` | — |
| `actor_id` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'), nullable=True)` | — |
| `reviewed_task_version` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `brief_revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `artifact_revision` | `Mapped[int]` | `mapped_column(Integer, nullable=False)` | — |
| `task_context_digest` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `run_id` | `Mapped[int \| None]` | `mapped_column(Integer, nullable=True)` | — |
| `candidate_digest` | `Mapped[str \| None]` | `mapped_column(String(64), nullable=True)` | — |
| `commit_sha` | `Mapped[str \| None]` | `mapped_column(String(64), nullable=True)` | — |
| `pr_url` | `Mapped[str \| None]` | `mapped_column(String(1024), nullable=True)` | — |
| `hold_reason` | `Mapped[str]` | `mapped_column(String(64), nullable=False)` | — |
| `reason` | `Mapped[str \| None]` | `mapped_column(Text, nullable=True)` | — |
| `evidence` | `Mapped[dict[str, Any]]` | `mapped_column(JSON, nullable=False)` | — |
| `observed_model` | `Mapped[str \| None]` | `mapped_column(String(255), nullable=True)` | — |
| `reviewed_packet_sha256` | `Mapped[str \| None]` | `mapped_column(String(64), nullable=True)` | — |
| `state` | `Mapped[str]` | `mapped_column(String(16), nullable=False, default='pending', server_default='pending')` | — |
| `closed_task_version` | `Mapped[int \| None]` | `mapped_column(Integer, nullable=True)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now, nullable=False)` | — |
| `closed_at` | `Mapped[datetime \| None]` | `mapped_column(UTCDateTime(), nullable=True)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskMergeApproval (backend/app/models/task_merge_approval.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/services/agent_work_service.py"]
    n4["approval_event (backend/app/services/merge_approval_service.py)"]
    n5["latest_for_assignment (backend/app/services/merge_approval_service.py)"]
    n6["latest_for_task (backend/app/services/merge_approval_service.py)"]
    n7["receipt (backend/app/services/merge_approval_service.py)"]
    n8["record_approval (backend/app/services/merge_approval_service.py)"]
    n9["require_redeemable (backend/app/services/merge_approval_service.py)"]
    n10["stale_reasons (backend/app/services/merge_approval_service.py)"]
    n11["backend/tests/test_delivery_merge_gate.py"]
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
    click n0 "../modules/task_merge_approval.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/agent_work_service.md"
    click n4 "../modules/merge_approval_service.md"
    click n5 "../modules/merge_approval_service.md"
    click n6 "../modules/merge_approval_service.md"
    click n7 "../modules/merge_approval_service.md"
    click n8 "../modules/merge_approval_service.md"
    click n9 "../modules/merge_approval_service.md"
    click n10 "../modules/merge_approval_service.md"
    click n11 "../modules/test_delivery_merge_gate.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_merge_approval](../modules/task_merge_approval.md) | 0 | `actor_id`, `artifact_revision`, `assignment_id`, `brief_revision`, `candidate_digest`, `closed_at`, `closed_task_version`, `commit_sha`, `created_at`, `evidence`, `hold_reason`, `id` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `agent_work_service` | import | [agent_work_service](../modules/agent_work_service.md) | — |
| `approval_event` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `latest_for_assignment` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `latest_for_task` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `receipt` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `record_approval` | call | [merge_approval_service](../modules/merge_approval_service.md) | 1 |
| `record_approval` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `require_redeemable` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `stale_reasons` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `test_delivery_merge_gate` | import | [test_delivery_merge_gate](../modules/test_delivery_merge_gate.md) | — |
