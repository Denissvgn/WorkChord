# PrerequisitesNotClosed

**Location:** `backend/app/services/accepted_prerequisites.py:174`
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
    n2["backend/app/routers/task_domain.py"]
    n3["backend/app/routers/tasks.py"]
    n4["require_closed_prerequisites (backend/app/services/accepted_prerequisites.py)"]
    n5["backend/tests/test_start_on_accepted_prerequisite.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/accepted_prerequisites.md"
    click n2 "../modules/routers_task_domain.md"
    click n3 "../modules/tasks.md"
    click n4 "../modules/accepted_prerequisites.md"
    click n5 "../modules/test_start_on_accepted_prerequisite.md"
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
| `task_domain` | import | [routers_task_domain](../modules/routers_task_domain.md) | — |
| `tasks` | import | [tasks](../modules/tasks.md) | — |
| `require_closed_prerequisites` | call | [accepted_prerequisites](../modules/accepted_prerequisites.md) | 1 |
| `test_start_on_accepted_prerequisite` | import | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) | — |
