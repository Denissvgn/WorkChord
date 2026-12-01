# TaskReviewRecord

**Location:** `backend/app/models/task_brief.py:44`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_brief](../modules/models_task_brief.md)

## Description

_Auto-generated from `TaskReviewRecord` in `backend/app/models/task_brief.py`._

Immutable authorized acceptance or rejection of a particular task, brief and artifact revision. Review is independent of execution and current evidence authorship; later edits invalidate the current projection without erasing this record.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `task_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('tasks.id', ondelete='SET NULL'), index=True)` | — |
| `original_task_id` | `Mapped[int]` | `mapped_column(Integer, index=True)` | — |
| `task_version` | `Mapped[int]` | `mapped_column(Integer)` | — |
| `brief_revision` | `Mapped[int]` | `mapped_column(Integer)` | — |
| `artifact_revision` | `Mapped[int]` | `mapped_column(Integer)` | — |
| `principal_id` | `Mapped[int \| None]` | `mapped_column(ForeignKey('principals.id', ondelete='RESTRICT'))` | — |
| `reviewed_task_version` | `Mapped[int \| None]` | `mapped_column(Integer)` | — |
| `verdict` | `Mapped[str]` | `mapped_column(String(16))` | — |
| `kind` | `Mapped[str]` | `mapped_column(String(32), default='review', server_default='review', nullable=False)` | — |
| `reason` | `Mapped[str]` | `mapped_column(Text)` | — |
| `evidence` | `Mapped[str]` | `mapped_column(Text)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskReviewRecord (backend/app/models/task_brief.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/delivery_observation.py"]
    n4["backend/app/models/task_acceptance.py"]
    n5["backend/app/routers/task_domain.py"]
    n6["backend/app/services/agent_work_service.py"]
    n7["backend/app/services/github_reconciliation_service.py"]
    n8["TaskBriefService.record_review (backend/app/services/task_brief_service.py)"]
    n9["backend/app/services/task_recovery_service.py"]
    n10["backend/app/services/task_review_projection.py"]
    n11["historical_acceptance (backend/tests/test_acceptance_attribution.py)"]
    n12["test_assigned_review_checks_secondary_merge_against_its_submission (backend/tests/test_delivery_merge_prerequisites.py)"]
    n13["test_first_observation_of_the_reviewed_candidate (backend/tests/test_delivery_merge_prerequisites.py)"]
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
    click n0 "../modules/models_task_brief.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/delivery_observation.md"
    click n4 "../modules/task_acceptance.md"
    click n5 "../modules/routers_task_domain.md"
    click n6 "../modules/agent_work_service.md"
    click n7 "../modules/github_reconciliation_service.md"
    click n8 "../modules/task_brief_service.md"
    click n9 "../modules/task_recovery_service.md"
    click n10 "../modules/task_review_projection.md"
    click n11 "../modules/test_acceptance_attribution.md"
    click n12 "../modules/test_delivery_merge_prerequisites.md"
    click n13 "../modules/test_delivery_merge_prerequisites.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_brief](../modules/models_task_brief.md) | 0 | `artifact_revision`, `brief_revision`, `created_at`, `evidence`, `id`, `kind`, `original_task_id`, `principal_id`, `reason`, `reviewed_task_version`, `task_id`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `delivery_observation` | import | [delivery_observation](../modules/delivery_observation.md) | — |
| `task_acceptance` | import | [task_acceptance](../modules/task_acceptance.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `agent_work_service` | import | [agent_work_service](../modules/agent_work_service.md) | — |
| `github_reconciliation_service` | import | [github_reconciliation_service](../modules/github_reconciliation_service.md) | — |
| `TaskBriefService.record_review` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `task_recovery_service` | import | [task_recovery_service](../modules/task_recovery_service.md) | — |
| `task_review_projection` | import | [task_review_projection](../modules/task_review_projection.md) | — |
| `historical_acceptance` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 1 |
| `test_assigned_review_checks_secondary_merge_against_its_submission` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |
| `test_first_observation_of_the_reviewed_candidate` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |

> References: showing 12 of 18 logical references; 6 omitted by the 12-row generated summary limit.
