# Provider

**Location:** `backend/tests/test_iteration_release.py:90`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_release](../modules/test_iteration_release.md)

## Description

The provider's view of the bare remote; tags, releases and checks are recorded in memory.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(bare)` | — | — |
| `current_base` | `(repository, base)` | — | — |
| `target_contains` | `(repository, revision, target)` | — | — |
| `commit_checks` | `(repository, commit)` | — | — |
| `file_bytes` | `(repository, commit, path)` | — | — |
| `tag` | `(repository, tag)` | — | — |
| `create_tag` | `(repository, tag, commit, message)` | — | — |
| `release` | `(repository, tag)` | — | — |
| `create_release` | `(repository, tag, name, notes)` | — | — |
| `changed_files` | `(repository, base, head)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Provider (backend/tests/test_iteration_release.py)"]
    n1["World.__init__ (backend/tests/test_iteration_release.py)"]
    n2["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_iteration_release.md"
    click n1 "../modules/test_iteration_release.md"
    click n2 "../modules/test_iteration_release_target.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_release](../modules/test_iteration_release.md) | 10 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `World.__init__` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
| `test_iteration_release_target` | import | [test_iteration_release_target](../modules/test_iteration_release_target.md) | — |
