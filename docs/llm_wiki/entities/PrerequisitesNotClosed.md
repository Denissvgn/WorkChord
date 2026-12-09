# PrerequisitesNotClosed

**Location:** `backend/app/services/accepted_prerequisites.py:183`
**Kind:** Class
**Bases:** `ValueError`
**Module:** [accepted_prerequisites](../modules/accepted_prerequisites.md)

## Description

Accepting work refused while prerequisites it links to are still open.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(task_id: int, visible: list[dict[str, Any]], hidden: int)` | — | — |
| `detail` | `() -> dict[str, Any]` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PrerequisitesNotClosed (backend/app/services/accepted_prerequisites.py)"]
    n1["ValueError"]
    n2["prerequisites_not_closed (backend/app/main.py)"]
    n3["backend/app/routers/task_domain.py"]
    n4["backend/app/routers/tasks.py"]
    n5["_refuse_open_prerequisites (backend/app/services/accepted_prerequisites.py)"]
    n6["backend/app/services/merge_approval_service.py"]
    n7["backend/tests/test_review_refusal_causes.py"]
    n8["backend/tests/test_start_on_accepted_prerequisite.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/accepted_prerequisites.md"
    click n2 "../modules/app_main.md"
    click n3 "../modules/routers_task_domain.md"
    click n4 "../modules/tasks.md"
    click n5 "../modules/accepted_prerequisites.md"
    click n6 "../modules/merge_approval_service.md"
    click n7 "../modules/test_review_refusal_causes.md"
    click n8 "../modules/test_start_on_accepted_prerequisite.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [accepted_prerequisites](../modules/accepted_prerequisites.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `ValueError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `prerequisites_not_closed` | type_reference | [app_main](../modules/app_main.md) | — |
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `tasks` | import | [tasks](../modules/tasks.md) | — |
| `_refuse_open_prerequisites` | call | [accepted_prerequisites](../modules/accepted_prerequisites.md) | 1 |
| `merge_approval_service` | import | [merge_approval_service](../modules/merge_approval_service.md) | — |
| `test_review_refusal_causes` | import | [test_review_refusal_causes](../modules/test_review_refusal_causes.md) | — |
| `test_start_on_accepted_prerequisite` | import | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) | — |
