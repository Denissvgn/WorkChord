# IdentitySubject

**Location:** `backend/app/models/identity.py:26`
**Kind:** Class
**Bases:** `Base`
**Module:** [models_identity](../modules/models_identity.md)

## Description

_Auto-generated from `IdentitySubject` in `backend/app/models/identity.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `id` | `Mapped[int]` | `mapped_column(Integer, primary_key=True)` | — |
| `principal_id` | `Mapped[int]` | `mapped_column(ForeignKey('principals.id', ondelete='CASCADE'), index=True)` | — |
| `issuer` | `Mapped[str]` | `mapped_column(String(512), nullable=False)` | — |
| `subject` | `Mapped[str]` | `mapped_column(String(255), nullable=False)` | — |
| `created_at` | `Mapped[datetime]` | `mapped_column(UTCDateTime(), default=utc_now)` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["IdentitySubject (backend/app/models/identity.py)"]
    n1["Base (backend/app/database.py)"]
    n2["backend/app/models/__init__.py"]
    n3["backend/app/models/task_acceptance.py"]
    n4["acting_principal_id (backend/app/services/identity_service.py)"]
    n5["IdentityService.finish_login (backend/app/services/identity_service.py)"]
    n6["backend/app/services/merge_approval_service.py"]
    n7["backend/tests/test_acceptance_attribution.py"]
    n8["human (backend/tests/test_iteration_date_move.py)"]
    n9["managed_store (backend/tests/test_managed_authority.py)"]
    n10["test_issuer_subject_unique_without_name_or_ip_identity (backend/tests/test_managed_authority.py)"]
    n11["test_recorded_provenance_allows_an_independent_review_of_work_merged_outside_runs (backend/tests/test_manual_provenance_record.py)"]
    n12["test_authenticated_manual_submission_and_assigned_agent_verdict (backend/tests/test_manual_review_provenance.py)"]
    n13["arrange (backend/tests/test_row_lock_races.py)"]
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
    click n0 "../modules/models_identity.md"
    click n1 "../modules/app_database.md"
    click n2 "../modules/models___init__.md"
    click n3 "../modules/task_acceptance.md"
    click n4 "../modules/identity_service.md"
    click n5 "../modules/identity_service.md"
    click n6 "../modules/merge_approval_service.md"
    click n7 "../modules/test_acceptance_attribution.md"
    click n8 "../modules/test_iteration_date_move.md"
    click n9 "../modules/test_managed_authority.md"
    click n10 "../modules/test_managed_authority.md"
    click n11 "../modules/test_manual_provenance_record.md"
    click n12 "../modules/test_manual_review_provenance.md"
    click n13 "../modules/test_row_lock_races.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [models_identity](../modules/models_identity.md) | 0 | `created_at`, `id`, `issuer`, `principal_id`, `subject` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Base` | [app_database](../modules/app_database.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `__init__` | import | [models___init__](../modules/models___init__.md) | — |
| `task_acceptance` | import | [task_acceptance](../modules/task_acceptance.md) | — |
| `acting_principal_id` | call | [identity_service](../modules/identity_service.md) | 1 |
| `IdentityService.finish_login` | call | [identity_service](../modules/identity_service.md) | 1 |
| `merge_approval_service` | import | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `test_acceptance_attribution` | import | [test_acceptance_attribution](../modules/test_acceptance_attribution.md) | — |
| `human` | call | [test_iteration_date_move](../modules/test_iteration_date_move.md) | 1 |
| `managed_store` | call | [test_managed_authority](../modules/test_managed_authority.md) | 1 |
| `test_issuer_subject_unique_without_name_or_ip_identity` | call | [test_managed_authority](../modules/test_managed_authority.md) | 1 |
| `test_recorded_provenance_allows_an_independent_review_of_work_merged_outside_runs` | call | [test_manual_provenance_record](../modules/test_manual_provenance_record.md) | 1 |
| `test_authenticated_manual_submission_and_assigned_agent_verdict` | call | [test_manual_review_provenance](../modules/test_manual_review_provenance.md) | 1 |
| `arrange` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
