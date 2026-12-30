# Current

**Location:** `backend/app/services/delivery_time.py:90`
**Kind:** Class
**Bases:** —
**Module:** [services_delivery_time](../modules/services_delivery_time.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

What the task's current submission is, as the history is judged against it.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `submitted` | `bool` | `False` | — |
| `revision` | `Optional[str]` | `None` | — |
| `merge_revision` | `Optional[str]` | `None` | — |
| `has_pull_request` | `bool` | `False` | — |
| `review_recorded` | `bool` | `False` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Current (backend/app/services/delivery_time.py)"]
    n1["missing_stages (backend/app/services/delivery_time.py)"]
    n2["_deployment (backend/app/services/delivery_time_service.py)"]
    n3["task_time (backend/app/services/delivery_time_service.py)"]
    n4["test_a_history_without_its_submitted_attempt_is_incomplete (backend/tests/test_delivery_time.py)"]
    n5["test_a_missing_end_leaves_the_recorded_window_incomplete (backend/tests/test_delivery_time.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/services_delivery_time.md"
    click n1 "../modules/services_delivery_time.md"
    click n2 "../modules/delivery_time_service.md"
    click n3 "../modules/delivery_time_service.md"
    click n4 "../modules/test_delivery_time.md"
    click n5 "../modules/test_delivery_time.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_delivery_time](../modules/services_delivery_time.md) | 0 | `has_pull_request`, `merge_revision`, `review_recorded`, `revision`, `submitted` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `missing_stages` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `_deployment` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `task_time` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `test_a_history_without_its_submitted_attempt_is_incomplete` | call | [test_delivery_time](../modules/test_delivery_time.md) | 1 |
| `test_a_missing_end_leaves_the_recorded_window_incomplete` | call | [test_delivery_time](../modules/test_delivery_time.md) | 1 |
