# GitHubCli

**Location:** `backend/app/cli/iteration_publish.py:60`
**Kind:** Class
**Bases:** —
**Module:** [iteration_publish](../modules/iteration_publish.md)

## Description

Small GitHub adapter using the host's authenticated gh installation.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(command_runner = subprocess.run, *, repository_root: Path \| None = None)` | — | — |
| `_run` | `(argv: list[str], *, cwd: Path \| None = None, stdin: str \| None = None) -> str` | — | — |
| `pull_requests` | `(repository: str, branch: str) -> list[dict[str, Any]]` | — | Every pull request of a branch, in any state. |
| `find_pull_request` | `(repository: str, branch: str) -> dict[str, Any] \| None` | — | — |
| `read_pull_request` | `(repository: str, number: int) -> dict` | — | — |
| `create_pull_request` | `(repository: str, branch: str, base: str, title: str, body: str) -> dict[str, Any]` | — | — |
| `push` | `(remote: str, branch: str, repository_root: Path, expected_head: str) -> None` | — | — |
| `verify_branch` | `(root: Path, record: dict, *, published: bool, earlier: str \| None = None) -> None` | — | Check the local candidate and its remote branch, which may still end at the named earlier commit. |
| `remote_head` | `(root: Path, record: dict) -> str \| None` | — | — |
| `default_branch` | `(root: Path, remote: str) -> str` | — | — |
| `published_branch_attached` | `(root: Path, record: dict) -> bool` | — | — |
| `attach_published_branch` | `(root: Path, record: dict) -> None` | — | — |
| `pull_request_for_merge` | `(repository: str, number: int) -> dict` | — | — |
| `required_checks_passed` | `(repository: str, number: int, required: list[str]) -> bool` | — | — |
| `merge_parents` | `(repository: str, merge_head: str) -> list[str]` | — | — |
| `target_contains` | `(repository: str, revision: str, target: str) -> bool` | — | — |
| `current_base` | `(repository: str, base: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubCli (backend/app/cli/iteration_publish.py)"]
    n1["GitHub (backend/tests/support/live_saved_work.py)"]
    n2["deliver (backend/app/cli/iteration_delivery.py)"]
    n3["dispatch (backend/app/cli/iteration_dispatch.py)"]
    n4["_publish (backend/app/cli/iteration_publish.py)"]
    n5["require_frozen_candidate (backend/app/cli/iteration_publish.py)"]
    n6["ReleaseGitHub.__init__ (backend/app/cli/iteration_release.py)"]
    n7["_observation (backend/app/cli/iteration_review.py)"]
    n8["execute (backend/app/cli/iteration_supervisor.py)"]
    n9["status (backend/app/cli/iteration_supervisor.py)"]
    n10["test_actual_git_push_uses_authorized_named_remote_across_restarts (backend/tests/test_iteration_publish.py)"]
    n11["test_github_cli_missing_pr_readback_is_actionable (backend/tests/test_iteration_publish.py)"]
    n12["test_github_cli_uses_supported_pr_shape_and_exact_draft_argv (backend/tests/test_iteration_publish.py)"]
    n13["test_github_current_base_uses_exact_remote_ref_lookup (backend/tests/test_iteration_publish.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    n8 --> n0
    n9 --> n0
    n10 --> n0
    n11 --> n0
    n12 --> n0
    n13 --> n0
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/live_saved_work.md"
    click n2 "../modules/iteration_delivery.md"
    click n3 "../modules/iteration_dispatch.md"
    click n4 "../modules/iteration_publish.md"
    click n5 "../modules/iteration_publish.md"
    click n6 "../modules/iteration_release.md"
    click n7 "../modules/iteration_review.md"
    click n8 "../modules/iteration_supervisor.md"
    click n9 "../modules/iteration_supervisor.md"
    click n10 "../modules/test_iteration_publish.md"
    click n11 "../modules/test_iteration_publish.md"
    click n12 "../modules/test_iteration_publish.md"
    click n13 "../modules/test_iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 17 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `GitHub` | [live_saved_work](../modules/live_saved_work.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `deliver` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `dispatch` | call | [iteration_dispatch](../modules/iteration_dispatch.md) | 1 |
| `_publish` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `require_frozen_candidate` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `ReleaseGitHub.__init__` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `_observation` | call | [iteration_review](../modules/iteration_review.md) | 1 |
| `execute` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `status` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `test_actual_git_push_uses_authorized_named_remote_across_restarts` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_missing_pr_readback_is_actionable` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_uses_supported_pr_shape_and_exact_draft_argv` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_current_base_uses_exact_remote_ref_lookup` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |

> References: showing 12 of 17 logical references; 5 omitted by the 12-row generated summary limit.
