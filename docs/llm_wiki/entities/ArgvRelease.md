# ArgvRelease

**Location:** `backend/tests/test_iteration_delivery_argv.py:20`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md)

## Description

A release that `workchord-iteration release` runs, with its journal in the directory of a supervised host.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(fleet, *, environment = 'shared', cleanup = False, relative = False)` | — | — |
| `hook` | `(name)` | — | — |
| `release` | `(*decisions, plan = None)` | — | — |
| `decide` | `(stage, **extra)` | — | — |
| `advance` | `(state)` | — | Run the release up to one state with its own command. |
| `decide_later` | `(stage, **extra)` | — | — |
| `everything` | `()` | — | All that a pass could change: files, provider and server. |
| `evidence` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ArgvRelease (backend/tests/test_iteration_delivery_argv.py)"]
    n1["test_argv_plan_is_refused_before_any_write (backend/tests/test_iteration_delivery_argv.py)"]
    n2["test_argv_release_is_refused_untouched_and_finished_by_its_own_command (backend/tests/test_iteration_delivery_argv.py)"]
    n3["test_tasks_of_a_finished_argv_release_leave_with_its_journal (backend/tests/test_iteration_delivery_argv.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/test_iteration_delivery_argv.md"
    click n1 "../modules/test_iteration_delivery_argv.md"
    click n2 "../modules/test_iteration_delivery_argv.md"
    click n3 "../modules/test_iteration_delivery_argv.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_argv_plan_is_refused_before_any_write` | call | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 1 |
| `test_argv_release_is_refused_untouched_and_finished_by_its_own_command` | call | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 1 |
| `test_tasks_of_a_finished_argv_release_leave_with_its_journal` | call | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 1 |
