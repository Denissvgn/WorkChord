# quota_review Module

**Path:** `backend/app/services/quota_review.py`

## Description

One operator disposition for a specific task and unchanged weekly drift.

This is advice for the supervising PM. It cannot grant an assignment, change
the checkpoint count, or relax admission, scheduling or execution policy.

## Imports

| Source | Symbols |
|--------|---------|
| `app.authority` | `AuthorityError` |
| `app.commands` | `PlanningConflict`, `atomic_command`, `commit_or_flush`, `lock_planning` |
| `app.http_authority` | `require_workspace_admin_authority` |
| `app.models.agent` | `TaskEvent` |
| `app.models.task` | `Task` |
| `app.schemas.iteration` | `QuotaReview`, `QuotaReviewDecision` |
| `app.services.iteration_service` | `IterationService` |
| `app.services.supplier_quota_service` | `STALE_AFTER` |
| `app.services.task_service` | `TaskService` |
| `app.utils.time` | `as_utc`, `utc_now` |
| `datetime` | `datetime` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `sqlalchemy` | `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/quota_review.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/quota_review.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (5) |
| Outbound | `backend` (10) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 14 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [QuotaReviewService](../entities/QuotaReviewService.md) | 109 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `review_snapshot` | `(summary, now, weights = None)` | — | Offer review only for a single drift warning counted again at Review. |
| `_decision_digest` | `(plan: str, event_id: int) -> str` | — | A form opened before another operator decision cannot replace that decision. |
| `_plan_digest` | *(async)* `(db, iteration_id, snapshot)` | — | — |
| `current_review` | *(async)* `(db, summary, weights = None)` | — | — |
