# World

**Location:** `backend/tests/support/delivery_time_world.py:64`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_world](../modules/delivery_time_world.md)

## Description

One project with one iteration, its deliveries, and a person who accepts them.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(db)` | — | — |
| `actor` | *(async)* `(**values)` | — | — |
| `task` | *(async)* `(**values)` | — | A task in the world's one project and iteration. |
| `run` | *(async)* `(task, start, end = None, *, status = None, revision = None, pull = None, actor = None, assignment = None, generation = 1)` | — | — |
| `link` | *(async)* `(task, number)` | — | — |
| `event` | *(async)* `(task, kind, clock, payload = None, *, actor = None)` | — | — |
| `review` | *(async)* `(task, assigned, decided = None, *, verdict = 'pass', state = None, pull = None, revision = None, merged = False)` | — | A verification assignment, and its verdict or its approval before the merge. |
| `_record` | `(task, clock, verdict)` | — | — |
| `status` | *(async)* `(task, clock, new)` | — | — |
| `accept` | *(async)* `(task, clock)` | — | Close the task with a recorded acceptance. |
| `delivered` | *(async)* `(*, start = '09:00', end = '09:50', accepted = None, revision = R1, pull = 39, **values)` | — | Submitted work with a linked pull request, accepted when a time is given. |
| `release` | *(async)* `(*tasks, environment = None)` | — | — |
| `deploy` | *(async)* `(release, revision, clock, decision = 'accepted', *, environment = 'production')` | — | — |
| `report` | *(async)* `(task, *entries, void = (), now = None)` | — | — |
| `catch_up` | *(async)* `(task)` | — | — |
| `read` | *(async)* `(task)` | — | — |
| `read_iteration` | *(async)* `()` | — | — |
| `stage_events` | *(async)* `(task)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["World (backend/tests/support/delivery_time_world.py)"]
    n1["world (backend/tests/test_delivery_time_catch_up.py)"]
    n2["world (backend/tests/test_delivery_time_records.py)"]
    n3["test_both_databases_and_both_transports_give_equal_bodies (backend/tests/test_delivery_time_routes.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/delivery_time_world.md"
    click n1 "../modules/test_delivery_time_catch_up.md"
    click n2 "../modules/test_delivery_time_records.md"
    click n3 "../modules/test_delivery_time_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_world](../modules/delivery_time_world.md) | 18 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `world` | call | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) | 1 |
| `world` | call | [test_delivery_time_records](../modules/test_delivery_time_records.md) | 1 |
| `test_both_databases_and_both_transports_give_equal_bodies` | call | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | 2 |
