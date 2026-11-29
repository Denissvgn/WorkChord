# DisposableProvider

**Location:** `backend/tests/test_iteration_supervisor.py:107`
**Kind:** Class
**Bases:** `FakeProvider`
**Module:** [test_iteration_supervisor](../modules/test_iteration_supervisor.md)

## Description

_Auto-generated from `DisposableProvider` in `backend/tests/test_iteration_supervisor.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(head)` | — | — |
| `push` | `(remote, branch, repository_root, expected_head)` | — | — |
| `remote_head` | `(root, record)` | — | — |
| `attach_published_branch` | `(root, record)` | — | — |
| `published_branch_attached` | `(root, record)` | — | — |
| `create_pull_request` | `(repository, branch, base, title, body)` | — | — |
| `pull_request_for_merge` | `(repository, number)` | — | — |
| `required_checks_passed` | `(repository, number, required)` | — | — |
| `merge_exact` | `(repository, number, head, base, base_head)` | — | — |
| `current_base` | `(repository, base)` | — | — |
| `merge_parents` | `(repository, merge_head)` | — | — |
| `target_contains` | `(repository, revision, target)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DisposableProvider (backend/tests/test_iteration_supervisor.py)"]
    n1["FakeProvider (backend/tests/test_iteration_publish.py)"]
    n2["runner (backend/tests/test_iteration_supervisor.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/test_iteration_supervisor.md"
    click n1 "../modules/test_iteration_publish.md"
    click n2 "../modules/test_iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 12 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `FakeProvider` | [test_iteration_publish](../modules/test_iteration_publish.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `runner` | call | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 1 |
