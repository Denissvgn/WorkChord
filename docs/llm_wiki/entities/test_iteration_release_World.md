# World

**Location:** `backend/tests/test_iteration_release.py:182`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_release](../modules/test_iteration_release.md)

## Description

_Auto-generated from `World` in `backend/tests/test_iteration_release.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root: Path)` | — | — |
| `task_journal` | `(task_id = 1, merge_head = None)` | — | — |
| `hook` | `(name, *, fail_flag = None, commit = None)` | — | — |
| `plan` | `(**overrides)` | — | — |
| `land_docs` | `()` | — | — |
| `decision` | `(stage, **extra)` | — | — |
| `run` | `(*decisions, plan = None, git_adapter = None)` | — | — |
| `state` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["World (backend/tests/test_iteration_release.py)"]
    n1["world (backend/tests/test_iteration_release.py)"]
    n2["Target.__init__ (backend/tests/test_iteration_release_target.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_iteration_release.md"
    click n1 "../modules/test_iteration_release.md"
    click n2 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_release](../modules/test_iteration_release.md) | 8 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `world` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
| `Target.__init__` | call | [test_iteration_release_target](../modules/test_iteration_release_target.md) | 1 |
