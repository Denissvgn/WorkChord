# QuotaReviewService

**Location:** `backend/app/services/quota_review.py:109`
**Kind:** Class
**Bases:** —
**Module:** [quota_review](../modules/quota_review.md)

## Description

_Auto-generated from `QuotaReviewService` in `backend/app/services/quota_review.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `record` | *(async)* `(iteration_id: int, data: QuotaReviewDecision) -> QuotaReview` | `@atomic_command` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaReviewService (backend/app/services/quota_review.py)"]
    n1["record_quota_review (backend/app/routers/iterations.py)"]
    n2["test_repeated_previews_write_nothing_and_keep_the_operators_decision (backend/tests/test_quota_drift_projection.py)"]
    n3["test_weekly_drift_disposition_is_one_task_and_one_observation (backend/tests/test_quota_planning.py)"]
    n4["test_profile_edits_preserve_the_forecast_but_expire_the_allowance (backend/tests/test_retained_estimate_revalidation.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/quota_review.md"
    click n1 "../modules/iterations.md"
    click n2 "../modules/test_quota_drift_projection.md"
    click n3 "../modules/test_quota_planning.md"
    click n4 "../modules/test_retained_estimate_revalidation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_review](../modules/quota_review.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_quota_review` | call | [iterations](../modules/iterations.md) | 1 |
| `test_repeated_previews_write_nothing_and_keep_the_operators_decision` | call | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | 1 |
| `test_weekly_drift_disposition_is_one_task_and_one_observation` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
| `test_profile_edits_preserve_the_forecast_but_expire_the_allowance` | call | [test_retained_estimate_revalidation](../modules/test_retained_estimate_revalidation.md) | 1 |
