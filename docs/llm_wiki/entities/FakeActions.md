# FakeActions

**Location:** `backend/tests/support/delivery_time_world.py:259`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_world](../modules/delivery_time_world.md)

## Description

A repository on GitHub: pull requests, commits, workflow runs, jobs and comparisons.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `pull` | `(number = 39, *, head = R1, branch = 'feature', opened = '08:00', merged = None, merge = MERGE, repository = REPOSITORY, base = 'main', updated = None)` | — | — |
| `commit` | `(sha, authored, *, committed = None, message = 'Work')` | `@staticmethod` | — |
| `run` | `(number, *jobs, revision = R1, branch = 'feature', event = 'pull_request', workflow = CI, created = None, status = 'completed', conclusion = 'success', attempt = 1, updated = None, repository = REPOSITORY, real = True)` | — | Add a workflow run, or replace the one with this number. ``real=False`` allows a job of a shape never seen. |
| `_listed` | `(query)` | — | — |
| `_page` | `(rows, query, name)` | `@staticmethod` | — |
| `_respond` | `(request)` | — | — |
| `install` | `(monkeypatch)` | — | — |
| `sent` | `(part = '')` | — | The requests since the last call that hold ``part``; the list starts again. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FakeActions (backend/tests/support/delivery_time_world.py)"]
    n1["github (backend/tests/test_delivery_time_catch_up.py)"]
    n2["github (backend/tests/test_delivery_time_records.py)"]
    n3["test_both_databases_and_both_transports_give_equal_bodies (backend/tests/test_delivery_time_routes.py)"]
    n4["test_nothing_private_goes_into_a_report_or_out_of_a_read (backend/tests/test_delivery_time_routes.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/delivery_time_world.md"
    click n1 "../modules/test_delivery_time_catch_up.md"
    click n2 "../modules/test_delivery_time_records.md"
    click n3 "../modules/test_delivery_time_routes.md"
    click n4 "../modules/test_delivery_time_routes.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_world](../modules/delivery_time_world.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `github` | call | [test_delivery_time_catch_up](../modules/test_delivery_time_catch_up.md) | 1 |
| `github` | call | [test_delivery_time_records](../modules/test_delivery_time_records.md) | 1 |
| `test_both_databases_and_both_transports_give_equal_bodies` | call | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | 1 |
| `test_nothing_private_goes_into_a_report_or_out_of_a_read` | call | [test_delivery_time_routes](../modules/test_delivery_time_routes.md) | 1 |
