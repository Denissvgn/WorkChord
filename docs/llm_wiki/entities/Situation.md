# Situation

**Location:** `backend/tests/test_iteration_saved_work_branches.py:20`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_saved_work_branches](../modules/test_iteration_saved_work_branches.md)

## Description

One saved commit on the attempt's branch `work`, one commit after `before`, and what else stands around it.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(world, task_id = 41, suffix = '')` | — | — |
| `name` | `(name)` | — | — |
| `git` | `(*args)` | — | — |
| `gone` | `(name = 'work')` | — | Take the attempt's branch and its worktree away here. |
| `later` | `()` | — | Go on from the saved commit in the attempt's worktree. |
| `branch` | `(name = 'other-task', at = None, *, tree = False)` | — | — |
| `detached` | `()` | — | — |
| `publish` | `(name = 'other-task', number = 9, *, at = None, **facts)` | — | — |
| `link` | `(*names)` | — | — |
| `link_pull` | `(number)` | — | — |
| `elsewhere` | `(kind = 'branch', *, nested = False, **facts)` | — | Another task of the project links something, as the project's tree shows it. |
| `step` | `(*extra)` | — | — |
| `settle` | `(**changes)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Situation (backend/tests/test_iteration_saved_work_branches.py)"]
    n1["at (backend/tests/test_iteration_saved_work_branches.py)"]
    n1 --> n0
    click n0 "../modules/test_iteration_saved_work_branches.md"
    click n1 "../modules/test_iteration_saved_work_branches.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_saved_work_branches](../modules/test_iteration_saved_work_branches.md) | 13 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `at` | call | [test_iteration_saved_work_branches](../modules/test_iteration_saved_work_branches.md) | 1 |
