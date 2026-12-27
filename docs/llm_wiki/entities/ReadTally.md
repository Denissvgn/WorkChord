# ReadTally

**Location:** `backend/app/cli/iteration_reads.py:117`
**Kind:** Class
**Bases:** —
**Module:** [iteration_reads](../modules/iteration_reads.md)

## Description

Counts and durations of one poll's reads. It keeps no path, identifier, header, body or error text.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `new_poll` | `()` | — | — |
| `_row` | `(name)` | — | — |
| `reused` | `(path)` | — | — |
| `request` | `(path, body)` | `@contextmanager` | Count one request around its exchange, in which the caller notes the HTTP status it got. |
| `rows` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReadTally (backend/app/cli/iteration_reads.py)"]
    n1["host (backend/app/cli/iteration_coordinator.py)"]
    n2["test_route_without_a_name_is_reported_as_other (backend/tests/test_iteration_coordinator.py)"]
    n3["test_tally_starts_again_with_each_poll_and_separates_throttled_reads (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_reads.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
    click n3 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_reads](../modules/iteration_reads.md) | 6 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `host` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `test_route_without_a_name_is_reported_as_other` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_tally_starts_again_with_each_poll_and_separates_throttled_reads` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
