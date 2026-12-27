# TaskReopened

**Location:** `backend/app/cli/iteration_release.py:85`
**Kind:** Class
**Bases:** `Stop`
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

A task of this release lost its acceptance; the PM acts before the release continues.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message: str)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskReopened (backend/app/cli/iteration_release.py)"]
    n1["Stop (backend/app/cli/iteration_release.py)"]
    n2["_task (backend/app/cli/iteration_release.py)"]
    n3["backend/tests/test_iteration_release_target.py"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Stop` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_task` | call | [iteration_release](../modules/iteration_release.md) | 2 |
| `test_iteration_release_target` | import | [test_iteration_release_target](../modules/test_iteration_release_target.md) | — |
