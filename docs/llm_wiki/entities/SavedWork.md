# SavedWork

**Location:** `backend/app/cli/iteration_recovery.py:406`
**Kind:** Class
**Bases:** —
**Module:** [iteration_recovery](../modules/iteration_recovery.md)

## Description

One reading of a task that waits with saved work, fact by fact.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(reader, item, earlier = None)` | — | — |
| `read` | *(async)* `(fact)` | — | — |
| `_list` | *(async)* `()` | — | — |
| `_item` | *(async)* `()` | — | — |
| `_task` | *(async)* `()` | — | — |
| `_prerequisite` | *(async)* `()` | — | — |
| `_run` | *(async)* `()` | — | — |
| `_output` | *(async)* `()` | — | — |
| `_commit` | *(async)* `()` | — | — |
| `_link_it` | `(others)` | — | The step that puts the attempt's branch at the commit. It names a branch only when that can be no one else's. |
| `_whose_changes` | `(changed)` | — | — |
| `_read_target` | `(git)` | — | Where the target branch ends now, with its commit in this repository. |
| `_read_branches` | `(git)` | — | The branches that hold the commit here or that WorkChord links, with their worktrees, remote heads and pull requests. |
| `_read_remote` | `(known)` | — | — |
| `_place` | `(head)` | — | — |
| `_contains` | `(older, newer)` | — | Whether one commit is in the history of another; None when nobody here or at GitHub can tell. |
| `_remote` | *(async)* `()` | — | — |
| `_merged` | `(pull)` | — | Whether the pull request was merged with the saved commit. |
| `_unusable` | `(own)` | — | Why `run` could not go on with the asked branches and the linked pull requests. |
| `_unclear` | `(branches, held)` | — | — |
| `_note` | `(branch)` | — | Whose branch the new attempt continues, and what is left alone. |
| `_checks` | *(async)* `()` | — | What `coordinate` asks before it gives out work, for the planned worker and reviewer. |
| `_decision` | *(async)* `()` | — | — |
| `_conflict` | *(async)* `()` | — | — |
| `_runtime` | *(async)* `()` | — | — |
| `_right` | *(async)* `()` | — | — |
| `_answer` | *(async)* `()` | — | Requeue the attempt, when both readings agree and this process is still the PM's only writer. |
| `_propose` | `()` | — | What a decision has to name so that this attempt, and no other, is requeued. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SavedWork (backend/app/cli/iteration_recovery.py)"]
    n1["_judge (backend/app/cli/iteration_recovery.py)"]
    n1 --> n0
    click n0 "../modules/iteration_recovery.md"
    click n1 "../modules/iteration_recovery.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_recovery](../modules/iteration_recovery.md) | 28 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_judge` | call | [iteration_recovery](../modules/iteration_recovery.md) | 2 |
