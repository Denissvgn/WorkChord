# FileGit

**Location:** `backend/tests/test_iteration_release.py:133`
**Kind:** Class
**Bases:** `LocalGit`
**Module:** [test_iteration_release](../modules/test_iteration_release.md)

## Description

The coordinator's Git with a local bare remote standing in for GitHub.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `check_remote` | `(remote, repository)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["FileGit (backend/tests/test_iteration_release.py)"]
    n1["LocalGit (backend/app/cli/iteration_release.py)"]
    n2["test_cleanup_removes_only_recorded_owned_and_merged_resources_on_replay (backend/tests/test_iteration_release.py)"]
    n3["test_git_adapter_matches_refs_exactly (backend/tests/test_iteration_release.py)"]
    n4["test_ignored_files_keep_a_worktree_in_place_unless_allowed (backend/tests/test_iteration_release.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_iteration_release.md"
    click n1 "../modules/iteration_release.md"
    click n2 "../modules/test_iteration_release.md"
    click n3 "../modules/test_iteration_release.md"
    click n4 "../modules/test_iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_release](../modules/test_iteration_release.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `LocalGit` | [iteration_release](../modules/iteration_release.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_cleanup_removes_only_recorded_owned_and_merged_resources_on_replay` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
| `test_git_adapter_matches_refs_exactly` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
| `test_ignored_files_keep_a_worktree_in_place_unless_allowed` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
