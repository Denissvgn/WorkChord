# Killed

**Location:** `backend/tests/support/wait_world.py:21`
**Kind:** Class
**Bases:** `BaseException`
**Module:** [wait_world](../modules/wait_world.md)

## Description

The process ends here. No handler of the command may catch it.

## Attributes

*No annotated attributes found.*

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Killed (backend/tests/support/wait_world.py)"]
    n1["BaseException"]
    n2["test_a_change_survives_the_end_of_the_process (backend/tests/test_iteration_wake.py)"]
    n3["test_a_named_cooldown_holds_across_calls_and_sets (backend/tests/test_iteration_wake.py)"]
    n4["test_everything_together (backend/tests/test_iteration_wake.py)"]
    n5["test_the_file_holds_what_a_restart_needs (backend/tests/test_iteration_wake.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/wait_world.md"
    click n2 "../modules/test_iteration_wake.md"
    click n3 "../modules/test_iteration_wake.md"
    click n4 "../modules/test_iteration_wake.md"
    click n5 "../modules/test_iteration_wake.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [wait_world](../modules/wait_world.md) | 0 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `BaseException` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_a_change_survives_the_end_of_the_process` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_a_named_cooldown_holds_across_calls_and_sets` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_everything_together` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
| `test_the_file_holds_what_a_restart_needs` | call | [test_iteration_wake](../modules/test_iteration_wake.md) | 1 |
