# Review

**Location:** `backend/app/cli/iteration_queue.py:257`
**Kind:** Class
**Bases:** —
**Module:** [iteration_queue](../modules/iteration_queue.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Review` in `backend/app/cli/iteration_queue.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `runtime` | `Runtime` | *required* | — |
| `assignment` | `int` | *required* | — |
| `version` | `int` | *required* | — |
| `task` | `dict` | `field(repr=False)` | — |
| `submission` | `dict` | `field(repr=False)` | — |
| `author` | `int` | *required* | — |
| `digest` | `str \| None` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `decide` | *(async)* `(verdict, *, evidence, reason, return_to = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Review (backend/app/cli/iteration_queue.py)"]
    n1["Runtime.review (backend/app/cli/iteration_queue.py)"]
    n2["backend/tests/test_iteration_coordinator.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_queue.md"
    click n1 "../modules/iteration_queue.md"
    click n2 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_queue](../modules/iteration_queue.md) | 1 | `assignment`, `author`, `digest`, `runtime`, `submission`, `task`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Runtime.review` | call | [iteration_queue](../modules/iteration_queue.md) | 1 |
| `test_iteration_coordinator` | import | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | — |
