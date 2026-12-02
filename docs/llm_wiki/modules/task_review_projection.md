# task_review_projection Module

**Path:** `backend/app/services/task_review_projection.py`

## Description

Read the current review and check the acting reviewer's work on the task.

## Imports

| Source | Symbols |
|--------|---------|
| `app.models.task` | `Task` |
| `app.models.task_acceptance` | `acceptance_exists`, `qualifying_acceptance`, `reviewer_contributed` |
| `app.models.task_brief` | `TaskReviewRecord` |
| `app.services.identity_service` | `acting_principal_id` |
| `sqlalchemy` | `and_`, `literal`, `or_`, `select` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend"]
    n1["backend/app/services/task_review_projection.py"]
    n0 --> n1
    n1 --> n0
    click n1 "../modules/task_review_projection.md"
```

> Module-level dependencies exceed the generated-diagram limits, so the diagram and table below group them by top-level package. Counts report the number of module neighbors in each package.

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | `backend` (8) |
| Outbound | `backend` (4) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

> All 12 module neighbor(s) are summarized by package because the module-level view exceeds the 12-node limit.

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `acting_reviewer_contributed` | *(async)* `(db)` | — | — |
| `has_current_acceptance` | *(async)* `(db, task, *, independent_only = False)` | — | — |
| `current_verdict` | *(async)* `(db, task_id, version)` | — | — |
