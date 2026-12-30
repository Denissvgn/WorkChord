# Checkout

**Location:** `backend/app/cli/iteration_recovery.py:177`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

## Description

Reads of the host's repository. They move no reference and change no worktree.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(root, remote)` | — | — |
| `_ask` | `(*args, answers = (0, 1))` | — | — |
| `has` | `(commit)` | — | — |
| `contains` | `(older, newer)` | — | — |
| `fetch` | `(branch)` | — | — |
| `worktrees_on` | `(commit)` | — | The worktrees that stand on the commit, each with its branch, or None when it is detached. |
| `changed` | `(worktree)` | — | — |
| `branches_from` | `(commit)` | — | The local branches that contain the commit, each with where it ends. |
| `conflicts` | `(target, commit)` | — | The files that a merge of the commit with the target cannot settle by itself. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Checkout (backend/app/cli/iteration_recovery.py)"]
    n1["Reader.__init__ (backend/app/cli/iteration_recovery.py)"]
    n2["test_a_commit_or_repository_that_is_not_here_holds (backend/tests/test_iteration_saved_work.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
    click n2 "../modules/test_iteration_saved_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Reader.__init__` | call | [iteration_recovery](../modules/iteration_recovery.md) | 1 |
| `test_a_commit_or_repository_that_is_not_here_holds` | call | [test_iteration_saved_work](../modules/test_iteration_saved_work.md) | 1 |
