# Attempt

**Location:** `backend/app/cli/iteration_queue.py:204`
**Kind:** Class
**Bases:** —
**Module:** [iteration_queue](../modules/iteration_queue.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Attempt` in `backend/app/cli/iteration_queue.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `runtime` | `Runtime` | *required* | — |
| `receipt` | `dict` | `field(repr=False)` | — |
| `context` | `dict` | `field(repr=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `fence` | `()` | — | — |
| `renew` | *(async)* `()` | — | — |
| `submit` | *(async)* `(*, summary, evidence, criteria, commit_url = None, pr_url = None)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Attempt (backend/app/cli/iteration_queue.py)"]
    n1["Attempt.renew (backend/app/cli/iteration_queue.py)"]
    n2["Runtime.begin (backend/app/cli/iteration_queue.py)"]
    n3["backend/tests/test_iteration_coordinator.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_queue.md"
    click n1 "../modules/iteration_queue.md"
    click n2 "../modules/iteration_queue.md"
    click n3 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_queue](../modules/iteration_queue.md) | 3 | `context`, `receipt`, `runtime` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Attempt.renew` | call | [iteration_queue](../modules/iteration_queue.md) | 1 |
| `Runtime.begin` | call | [iteration_queue](../modules/iteration_queue.md) | 1 |
| `test_iteration_coordinator` | import | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | — |
