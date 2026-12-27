# LocalGit

**Location:** `backend/app/cli/iteration_release.py:255`
**Kind:** Class
**Bases:** —
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

Recorded local and remote Git resources in the coordinator's repository.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root: Path)` | — | — |
| `_git` | `(*args: str, cwd: Path \| None = None, check: bool = True) -> subprocess.CompletedProcess` | — | — |
| `check_remote` | `(remote: str, repository: str) -> list[str]` | — | — |
| `remote_urls` | `(remote: str) -> list[str]` | — | — |
| `worktrees` | `() -> dict[str, dict]` | — | — |
| `dirty` | `(path: str, *, allow_ignored: bool = False) -> bool` | — | — |
| `remove_worktree` | `(path: str) -> None` | — | — |
| `branch_head` | `(name: str) -> str \| None` | — | — |
| `delete_branch` | `(name: str, expected: str) -> None` | — | — |
| `remote_head` | `(remote: str, name: str) -> str \| None` | — | — |
| `delete_remote_branch` | `(remote: str, name: str, expected: str) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LocalGit (backend/app/cli/iteration_release.py)"]
    n1["FileGit (backend/tests/test_iteration_release.py)"]
    n2["_run_release (backend/app/cli/iteration_delivery.py)"]
    n3["_clients (backend/app/cli/iteration_release.py)"]
    n4["ArgvRelease.release (backend/tests/test_iteration_delivery_argv.py)"]
    n5["backend/tests/test_iteration_release.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/test_iteration_release.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_release.md"
    click n4 "../modules/test_iteration_delivery_argv.md"
    click n5 "../modules/test_iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 11 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `FileGit` | [test_iteration_release](../modules/test_iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_run_release` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `_clients` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `ArgvRelease.release` | call | [test_iteration_delivery_argv](../modules/test_iteration_delivery_argv.md) | 1 |
| `test_iteration_release` | import | [test_iteration_release](../modules/test_iteration_release.md) | — |
