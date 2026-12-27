# Polls

**Location:** `backend/tests/test_iteration_coordinator.py:9208`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_coordinator](../modules/test_iteration_coordinator.md)

## Description

One writer against the mock service. Records each request with the pass that sent it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(scope, respond, monkeypatch, *, change = None, clock = None)` | — | — |
| `serve` | *(async)* `(request)` | — | — |
| `__aenter__` | *(async)* `()` | — | — |
| `__aexit__` | *(async)* `(*unused)` | — | — |
| `poll` | *(async)* `()` | — | — |
| `sent` | `(path, phase = None)` | — | — |
| `capacity_reads` | `(phase = 'selection')` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Polls (backend/tests/test_iteration_coordinator.py)"]
    n1["both_ways (backend/tests/test_iteration_coordinator.py)"]
    n2["test_confirmation_and_the_write_send_every_read (backend/tests/test_iteration_coordinator.py)"]
    n3["test_no_answer_outlives_its_writer_or_process (backend/tests/test_iteration_coordinator.py)"]
    n4["test_refused_read_holds_no_later_than_the_confirmation (backend/tests/test_iteration_coordinator.py)"]
    n5["test_two_polls_of_one_writer_share_nothing_and_a_handover_stops_both (backend/tests/test_iteration_coordinator.py)"]
    n6["test_unseen_change_is_held_by_the_confirmation_pass (backend/tests/test_iteration_coordinator.py)"]
    n7["test_unseen_change_waits_for_the_next_poll_when_nothing_is_eligible (backend/tests/test_iteration_coordinator.py)"]
    n8["test_writers_of_two_projects_read_only_for_themselves (backend/tests/test_iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    click n0 "../modules/test_iteration_coordinator.md"
    click n1 "../modules/test_iteration_coordinator.md"
    click n2 "../modules/test_iteration_coordinator.md"
    click n3 "../modules/test_iteration_coordinator.md"
    click n4 "../modules/test_iteration_coordinator.md"
    click n5 "../modules/test_iteration_coordinator.md"
    click n6 "../modules/test_iteration_coordinator.md"
    click n7 "../modules/test_iteration_coordinator.md"
    click n8 "../modules/test_iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `both_ways` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_confirmation_and_the_write_send_every_read` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_no_answer_outlives_its_writer_or_process` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_refused_read_holds_no_later_than_the_confirmation` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 2 |
| `test_two_polls_of_one_writer_share_nothing_and_a_handover_stops_both` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_unseen_change_is_held_by_the_confirmation_pass` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 2 |
| `test_unseen_change_waits_for_the_next_poll_when_nothing_is_eligible` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 1 |
| `test_writers_of_two_projects_read_only_for_themselves` | call | [test_iteration_coordinator](../modules/test_iteration_coordinator.md) | 2 |
