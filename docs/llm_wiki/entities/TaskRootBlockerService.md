# TaskRootBlockerService

**Location:** `backend/app/services/task_root_blocker_service.py:21`
**Kind:** Class
**Bases:** —
**Module:** [task_root_blocker_service](../modules/task_root_blocker_service.md)

## Description

_Auto-generated from `TaskRootBlockerService` in `backend/app/services/task_root_blocker_service.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `root_blocker` | *(async)* `(task_id, *, language = None)` | — | Walk the incomplete dependencies of a task to the first task blocked for its own reason. |
| `_incomplete_dependencies` | *(async)* `(task)` | — | Incomplete prerequisites of a planned task, or incomplete children of a summary task, in one query. |
| `_walk` | *(async)* `(task, state, depth)` | — | — |
| `_result` | `(task, code, message, next_action)` | `@staticmethod` | — |
| `_deferred` | *(async)* `(task)` | — | — |
| `_own_blocker` | *(async)* `(task, language)` | — | — |
| `_postponed` | *(async)* `(task, language)` | — | — |
| `_leaf` | `(task, language)` | `@staticmethod` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskRootBlockerService (backend/app/services/task_root_blocker_service.py)"]
    n1["TaskBulkOperationService._status_transition_error (backend/app/services/task_bulk_operation_service.py)"]
    n2["TaskDomainService.allowed_actions (backend/app/services/task_domain_service.py)"]
    n3["TaskStatusService.change_status (backend/app/services/task_status_service.py)"]
    n4["test_a_prerequisite_that_is_not_accepted_is_still_refused (backend/tests/test_start_on_accepted_prerequisite.py)"]
    n5["World.root (backend/tests/test_start_without_dates.py)"]
    n6["test_branch_with_its_own_reason_beats_a_generic_leaf (backend/tests/test_task_root_blocker.py)"]
    n7["test_cycles_and_long_chains_end_the_walk (backend/tests/test_task_root_blocker.py)"]
    n8["test_stopped_dependencies_are_their_own_reason (backend/tests/test_task_root_blocker.py)"]
    n9["test_summary_dependency_descends_into_incomplete_children (backend/tests/test_task_root_blocker.py)"]
    n10["test_unblocked_chain_ends_at_the_incomplete_task_and_does_not_change_what_blocks (backend/tests/test_task_root_blocker.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    click n0 "../modules/task_root_blocker_service.md"
    click n1 "../modules/task_bulk_operation_service.md"
    click n2 "../modules/task_domain_service.md"
    click n3 "../modules/task_status_service.md"
    click n4 "../modules/test_start_on_accepted_prerequisite.md"
    click n5 "../modules/test_start_without_dates.md"
    click n6 "../modules/test_task_root_blocker.md"
    click n7 "../modules/test_task_root_blocker.md"
    click n8 "../modules/test_task_root_blocker.md"
    click n9 "../modules/test_task_root_blocker.md"
    click n10 "../modules/test_task_root_blocker.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [task_root_blocker_service](../modules/task_root_blocker_service.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `TaskBulkOperationService._status_transition_error` | call | [task_bulk_operation_service](../modules/task_bulk_operation_service.md) | 1 |
| `TaskDomainService.allowed_actions` | call | [task_domain_service](../modules/task_domain_service.md) | 1 |
| `TaskStatusService.change_status` | call | [task_status_service](../modules/task_status_service.md) | 1 |
| `test_a_prerequisite_that_is_not_accepted_is_still_refused` | call | [test_start_on_accepted_prerequisite](../modules/test_start_on_accepted_prerequisite.md) | 3 |
| `World.root` | call | [test_start_without_dates](../modules/test_start_without_dates.md) | 1 |
| `test_branch_with_its_own_reason_beats_a_generic_leaf` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 1 |
| `test_cycles_and_long_chains_end_the_walk` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 2 |
| `test_stopped_dependencies_are_their_own_reason` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 2 |
| `test_summary_dependency_descends_into_incomplete_children` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 1 |
| `test_unblocked_chain_ends_at_the_incomplete_task_and_does_not_change_what_blocks` | call | [test_task_root_blocker](../modules/test_task_root_blocker.md) | 2 |
