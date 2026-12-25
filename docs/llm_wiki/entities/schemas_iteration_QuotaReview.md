# QuotaReview

**Location:** `backend/app/schemas/iteration.py:233`
**Kind:** Pydantic model
**Bases:** `BaseModel`
**Module:** [schemas_iteration](../modules/schemas_iteration.md)

## Description

A weekly drift decision only applies to this exact plan and observation.

## Attributes

| Name | Type | Wire name | Required | Nullable | Default | Constraints | Examples | Description |
|------|------|-----------|----------|----------|---------|-------------|-------------|----------|
| `digest` | `str` | `digest` | Yes | No | — | — | — | — |
| `at_risk_task_ids` | `list[int]` | `at_risk_task_ids` | Yes | No | — | — | — | — |
| `observed_at` | `datetime` | `observed_at` | Yes | No | — | — | — | — |
| `expires_at` | `datetime` | `expires_at` | Yes | No | — | — | — | — |
| `allowed_task_id` | `int \| None` | `allowed_task_id` | No | Yes | `None` | — | — | — |
| `allowed_task_version` | `int \| None` | `allowed_task_version` | No | Yes | `None` | — | — | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["QuotaReview (backend/app/schemas/iteration.py)"]
    n1["BaseModel"]
    n2["record_quota_review (backend/app/routers/iterations.py)"]
    n3["QuotaReviewService.record (backend/app/services/quota_review.py)"]
    n4["review_snapshot (backend/app/services/quota_review.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/schemas_iteration.md"
    click n2 "../modules/iterations.md"
    click n3 "../modules/quota_review.md"
    click n4 "../modules/quota_review.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [schemas_iteration](../modules/schemas_iteration.md) | 0 | `allowed_task_id`, `allowed_task_version`, `at_risk_task_ids`, `digest`, `expires_at`, `observed_at` |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseModel` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `record_quota_review` | type_reference | [iterations](../modules/iterations.md) | — |
| `QuotaReviewService.record` | type_reference | [quota_review](../modules/quota_review.md) | — |
| `review_snapshot` | call | [quota_review](../modules/quota_review.md) | 1 |
