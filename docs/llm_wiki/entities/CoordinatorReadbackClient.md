# CoordinatorReadbackClient

**Location:** `backend/app/cli/iteration_publish.py:401`
**Kind:** Class
**Bases:** —
**Module:** [iteration_publish](../modules/iteration_publish.md)

## Description

Separate admin-scoped canonical task read; never constructed by worker flow.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(origin: str, key: str)` | — | — |
| `task` | `(task_id: int) -> dict[str, Any]` | — | — |
| `timeline` | `(task_id: int) -> list[dict[str, Any]]` | — | The task's whole history, oldest first, however long it has grown. |
| `verification_assignments` | `(task_id: int) -> list[dict[str, Any]]` | — | Every verification assignment the server recorded for this task. |
| `assignments` | `(task_id: int, purpose: str) -> list[dict[str, Any]]` | — | — |
| `_pages` | `(path, params, subject)` | — | — |
| `_read` | `(path, params = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CoordinatorReadbackClient (backend/app/cli/iteration_publish.py)"]
    n1["_coordinator (backend/app/cli/iteration_advisory.py)"]
    n2["deliver (backend/app/cli/iteration_delivery.py)"]
    n3["coordinator_client (backend/app/cli/iteration_publish.py)"]
    n4["coordinator_readback (backend/app/cli/iteration_publish.py)"]
    n5["_prerequisite_reader (backend/app/cli/iteration_supervisor.py)"]
    n6["test_coordinator_readback_holds_when_current_task_is_rework_and_uses_admin_header (backend/tests/test_iteration_publish.py)"]
    n7["test_coordinator_reads_a_long_task_history_through_every_page (backend/tests/test_iteration_publish.py)"]
    n8["_guard (backend/tests/test_iteration_review.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/iteration_advisory.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_publish.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/test_iteration_publish.md"
    click n7 "../modules/test_iteration_publish.md"
    click n8 "../modules/test_iteration_review.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_coordinator` | call | [iteration_advisory](../modules/iteration_advisory.md) | 1 |
| `deliver` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `coordinator_client` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `coordinator_readback` | type_reference | [iteration_publish](../modules/iteration_publish.md) | — |
| `_prerequisite_reader` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `test_coordinator_readback_holds_when_current_task_is_rework_and_uses_admin_header` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_coordinator_reads_a_long_task_history_through_every_page` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `_guard` | call | [test_iteration_review](../modules/test_iteration_review.md) | 1 |
