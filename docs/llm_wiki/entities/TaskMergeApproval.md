# TaskMergeApproval

**Location:** `backend/app/models/task_merge_approval.py:26`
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
| `assignment_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('agent_task_assignments.id', ondelete='CASCADE'), index=True, nullable=True)` | — |
| `actor_id` | `Mapped[int \| None]` | `mapped_column(Integer, nullable=True)` | — |
| `approver_kind` | `Mapped[str]` | `mapped_column(String(16), nullable=False, default='agent', server_default='agent')` | — |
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
| `override_reason` | `Mapped[str \| None]` | `mapped_column(Text, nullable=True)` | — |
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
    n3["_current (backend/app/services/accepted_prerequisites.py)"]
    n4["_latest_approvals (backend/app/services/accepted_prerequisites.py)"]
    n5["acceptance_flags (backend/app/services/accepted_prerequisites.py)"]
    n6["awaiting_merge_approval (backend/app/services/accepted_prerequisites.py)"]
    n7["awaiting_merge_approvals (backend/app/services/accepted_prerequisites.py)"]
    n8["start_eligible (backend/app/services/accepted_prerequisites.py)"]
    n9["backend/app/services/agent_work_service.py"]
    n10["_approver_authority (backend/app/services/merge_approval_service.py)"]
    n11["approval_event (backend/app/services/merge_approval_service.py)"]
    n12["close_on_verified_merge (backend/app/services/merge_approval_service.py)"]
    n13["latest_for_assignment (backend/app/services/merge_approval_service.py)"]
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
    click n0 "../modules/task_merge_approval.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/accepted_prerequisites.md"
    click n4 "../modules/accepted_prerequisites.md"
    click n5 "../modules/accepted_prerequisites.md"
    click n6 "../modules/accepted_prerequisites.md"
    click n7 "../modules/accepted_prerequisites.md"
    click n8 "../modules/accepted_prerequisites.md"
    click n9 "../modules/agent_work_service.md"
    click n10 "../modules/merge_approval_service.md"
    click n11 "../modules/merge_approval_service.md"
    click n12 "../modules/merge_approval_service.md"
    click n13 "../modules/merge_approval_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_merge_approval](../modules/task_merge_approval.md) | 0 | `actor_id`, `approver_kind`, `artifact_revision`, `assignment_id`, `brief_revision`, `candidate_digest`, `closed_at`, `closed_task_version`, `commit_sha`, `created_at`, `evidence`, `hold_reason` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `_current` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `_latest_approvals` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `acceptance_flags` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `awaiting_merge_approval` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `awaiting_merge_approvals` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `start_eligible` | type_reference | [accepted_prerequisites](../modules/accepted_prerequisites.md) | — |
| `agent_work_service` | import | [agent_work_service](../modules/agent_work_service.md) | — |
| `_approver_authority` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `approval_event` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `close_on_verified_merge` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `latest_for_assignment` | type_reference | [merge_approval_service](../modules/merge_approval_service.md) | — |

> References: showing 12 of 27 logical references; 15 omitted by the 12-row generated summary limit.
