# Writer

**Location:** `backend/app/cli/iteration_coordinator.py:568`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Writer` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `scope` | `Scope` | *required* | — |
| `session` | `Connection` | *required* | — |
| `generation` | `int` | *required* | — |
| `expiry` | `datetime` | *required* | — |
| `_last_pm_contact` | `str \| None` | `field(default=None, init=False, repr=False, compare=False)` | — |
| `_pending_pm_contact` | `str \| None` | `field(default=None, init=False, repr=False, compare=False)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `_remember_pm_contact` | `(*contacts)` | — | — |
| `_set_pending_pm_contact` | `(contact)` | — | — |
| `check` | *(async)* `(clock)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Writer (backend/app/cli/iteration_coordinator.py)"]
    n1["activate (backend/app/cli/iteration_coordinator.py)"]
    n2["test_initial_writer_access_denial_keeps_contact_isolated_to_the_writer (backend/tests/test_iteration_coordinator.py)"]
    n3["test_no_answer_outlives_its_writer_or_process (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
    click n3 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 3 | `_last_pm_contact`, `_pending_pm_contact`, `expiry`, `generation`, `scope`, `session` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `activate` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `test_initial_writer_access_denial_keeps_contact_isolated_to_the_writer` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_no_answer_outlives_its_writer_or_process` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
