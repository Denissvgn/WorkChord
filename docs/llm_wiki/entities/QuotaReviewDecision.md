# QuotaReviewDecision

**Location:** `backend/app/schemas/iteration.py:243`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

_Auto-generated from `QuotaReviewDecision` in `backend/app/schemas/iteration.py`._

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `digest` | `str` | `digest` | Yes | No | — | pattern='^[a-f0-9]{64}$' | — | — |
| `task_id` | `int` | `task_id` | Yes | No | — | gt=0 | — | — |
| `task_version` | `int` | `task_version` | Yes | No | — | gt=0 | — | — |
| `decision` | `Literal['allow', 'hold']` | `decision` | Yes | No | — | — | — | — |
| `reason` | `str` | `reason` | Yes | No | — | max_length=1000; min_length=1; pattern='\\S' | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaReviewDecision (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["record_quota_review (backend/app/routers/iterations.py)"]
    n3["QuotaReviewService.record (backend/app/services/quota_review.py)"]
    n4["test_repeated_previews_write_nothing_and_keep_the_operators_decision (backend/tests/test_quota_drift_projection.py)"]
    n5["test_weekly_drift_disposition_is_one_task_and_one_observation (backend/tests/test_quota_planning.py)"]
    n6["test_profile_edits_preserve_the_forecast_but_expire_the_allowance (backend/tests/test_retained_estimate_revalidation.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iterations.md"
    click n3 "../modules/quota_review.md"
    click n4 "../modules/test_quota_drift_projection.md"
    click n5 "../modules/test_quota_planning.md"
    click n6 "../modules/test_retained_estimate_revalidation.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `decision`, `digest`, `reason`, `task_id`, `task_version` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_quota_review` | type_reference | [iterations](../modules/iterations.md) | — |
| `QuotaReviewService.record` | type_reference | [quota_review](../modules/quota_review.md) | — |
| `test_repeated_previews_write_nothing_and_keep_the_operators_decision` | call | [test_quota_drift_projection](../modules/test_quota_drift_projection.md) | 1 |
| `test_weekly_drift_disposition_is_one_task_and_one_observation` | call | [test_quota_planning](../modules/test_quota_planning.md) | 1 |
| `test_profile_edits_preserve_the_forecast_but_expire_the_allowance` | call | [test_retained_estimate_revalidation](../modules/test_retained_estimate_revalidation.md) | 1 |
