# RawTransaction

**Location:** `backend/tests/support/lock_races.py:225`
**Kind:** Class
**Bases:** —
**Module:** [lock_races](../modules/lock_races.md)

## Description

Another command, reduced to the rows that it locks one after the other.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(url: Any)` | — | — |
| `execute` | *(async)* `(statement: str) -> None` | — | — |
| `commit` | `() -> None` | — | — |
| `close` | `() -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RawTransaction (backend/tests/support/lock_races.py)"]
    n1["held_after_its_lock (backend/tests/test_row_lock_races.py)"]
    n2["test_a_correction_after_the_task_moved_waits_without_holding_an_iteration (backend/tests/test_row_lock_races.py)"]
    n3["test_a_correction_over_two_iterations_that_finds_the_task_busy (backend/tests/test_row_lock_races.py)"]
    n4["test_a_report_for_a_task_that_leaves_its_only_iteration_while_it_waits (backend/tests/test_row_lock_races.py)"]
    n5["test_a_report_for_a_task_that_moves_while_it_waits (backend/tests/test_row_lock_races.py)"]
    n6["test_recording_that_an_agent_was_seen_holds_no_lock (backend/tests/test_row_lock_races.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/lock_races.md"
    click n1 "../modules/test_row_lock_races.md"
    click n2 "../modules/test_row_lock_races.md"
    click n3 "../modules/test_row_lock_races.md"
    click n4 "../modules/test_row_lock_races.md"
    click n5 "../modules/test_row_lock_races.md"
    click n6 "../modules/test_row_lock_races.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [lock_races](../modules/lock_races.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `held_after_its_lock` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_a_correction_after_the_task_moved_waits_without_holding_an_iteration` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_a_correction_over_two_iterations_that_finds_the_task_busy` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_a_report_for_a_task_that_leaves_its_only_iteration_while_it_waits` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_a_report_for_a_task_that_moves_while_it_waits` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
| `test_recording_that_an_agent_was_seen_holds_no_lock` | call | [test_row_lock_races](../modules/test_row_lock_races.md) | 1 |
