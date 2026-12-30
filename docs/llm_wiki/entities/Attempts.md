# Attempts

**Location:** `backend/tests/test_iteration_kept_decision.py:23`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_kept_decision](../modules/test_iteration_kept_decision.md)

## Description

The attempts of one task, one after the other, each with the journal that its `run` left on the host.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(world, task_id = 1, worker = WORKER)` | — | — |
| `task` | `()` | `@property` | — |
| `state` | `(status, **facts)` | — | — |
| `journal` | `(name, stage = 'prepared', **changes)` | — | The journal of the attempt of now. It stopped at its push, or its work was submitted. |
| `resume` | `(name)` | — | A decision for the attempt that ended, and the pass that uses it. |
| `begin` | `()` | — | — |
| `submit` | `(name)` | — | The attempt of now has submitted its work. |
| `lose` | `()` | — | The attempt of now is sealed, and nobody has released it. |
| `release` | `()` | — | The PM releases the sealed attempt, estimates its commit and assesses the task. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Attempts (backend/tests/test_iteration_kept_decision.py)"]
    n1["task (backend/tests/test_iteration_kept_decision.py)"]
    n2["test_two_ended_attempts_and_a_third (backend/tests/test_iteration_kept_decision.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_iteration_kept_decision.md"
    click n1 "../modules/test_iteration_kept_decision.md"
    click n2 "../modules/test_iteration_kept_decision.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_kept_decision](../modules/test_iteration_kept_decision.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `task` | call | [test_iteration_kept_decision](../modules/test_iteration_kept_decision.md) | 1 |
| `test_two_ended_attempts_and_a_third` | call | [test_iteration_kept_decision](../modules/test_iteration_kept_decision.md) | 1 |
