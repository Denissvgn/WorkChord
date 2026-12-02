# TaskProgressRecord

**Location:** `backend/app/models/task_brief.py:30`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_task_brief](../modules/models_task_brief.md)

## Description

_Auto-generated from `TaskProgressRecord` in `backend/app/models/task_brief.py`._

Immutable worker-reported criterion states, evidence and artifact links, bound to the brief and artifact revision. Reporting progress grants no acceptance authority.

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
| `payload` | `Mapped[dict]` | `mapped_column(JSON)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskProgressRecord (backend/app/models/task_brief.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/mcp_agent_tools.py"]
    n3["backend/app/models/__init__.py"]
    n4["backend/app/models/task_acceptance.py"]
    n5["backend/app/routers/task_domain.py"]
    n6["backend/app/services/github_reconciliation_service.py"]
    n7["backend/app/services/review_provenance.py"]
    n8["TaskBriefService.write_progress (backend/app/services/task_brief_service.py)"]
    n9["backend/app/services/task_recovery_service.py"]
    n10["test_historical_progress_attribution_uses_the_matching_audit_event (backend/tests/test_acceptance_attribution.py)"]
    n11["backend/tests/test_criterion_evidence_contract.py"]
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
    click n2 "../modules/mcp_agent_tools.md"
    click n3 "../modules/models___init__.md"
    click n4 "../modules/task_acceptance.md"
    click n5 "../modules/routers_task_domain.md"
    click n6 "../modules/github_reconciliation_service.md"
    click n7 "../modules/review_provenance.md"
    click n8 "../modules/task_brief_service.md"
    click n9 "../modules/task_recovery_service.md"
    click n10 "../modules/test_acceptance_attribution.md"
    click n11 "../modules/test_criterion_evidence_contract.md"
    click n12 "../modules/test_delivery_merge_prerequisites.md"
    click n13 "../modules/test_delivery_merge_prerequisites.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_task_brief](../modules/models_task_brief.md) | 0 | `artifact_revision`, `brief_revision`, `created_at`, `id`, `original_task_id`, `payload`, `principal_id`, `task_id`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `mcp_agent_tools` | import | [mcp_agent_tools](../modules/mcp_agent_tools.md) | — |
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `task_acceptance` | import | [task_acceptance](../modules/task_acceptance.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `github_reconciliation_service` | import | [github_reconciliation_service](../modules/github_reconciliation_service.md) | — |
| `review_provenance` | import | [review_provenance](../modules/review_provenance.md) | — |
| `TaskBriefService.write_progress` | call | [task_brief_service](../modules/task_brief_service.md) | 1 |
| `task_recovery_service` | import | [task_recovery_service](../modules/task_recovery_service.md) | — |
| `test_historical_progress_attribution_uses_the_matching_audit_event` | call | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | 1 |
| `test_criterion_evidence_contract` | import | [test_criterion_evidence_contract](../modules/test_criterion_evidence_contract.md) | — |
| `test_assigned_review_checks_secondary_merge_against_its_submission` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |
| `test_first_observation_of_the_reviewed_candidate` | call | [test_delivery_merge_prerequisites](../modules/test_delivery_merge_prerequisites.md) | 1 |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
