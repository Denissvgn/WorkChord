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
| `find_pull_request` | `(repository: str, branch: str) -> dict[str, Any] \| None` | — | — |
| `create_pull_request` | `(repository: str, branch: str, base: str, title: str, body: str) -> dict[str, Any]` | — | — |
| `push` | `(remote: str, branch: str, repository_root: Path, expected_head: str) -> None` | — | — |
| `verify_branch` | `(root: Path, record: dict, *, published: bool) -> None` | — | — |
| `remote_head` | `(root: Path, record: dict) -> str \| None` | — | — |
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
    n1["dispatch (backend/app/cli/iteration_dispatch.py)"]
    n2["_publish (backend/app/cli/iteration_publish.py)"]
    n3["main (backend/app/cli/iteration_publish.py)"]
    n4["execute (backend/app/cli/iteration_supervisor.py)"]
    n5["status (backend/app/cli/iteration_supervisor.py)"]
    n6["test_actual_git_push_uses_authorized_named_remote_across_restarts (backend/tests/test_iteration_publish.py)"]
    n7["test_github_cli_missing_pr_readback_is_actionable (backend/tests/test_iteration_publish.py)"]
    n8["test_github_cli_uses_supported_pr_shape_and_exact_draft_argv (backend/tests/test_iteration_publish.py)"]
    n9["test_github_current_base_uses_exact_remote_ref_lookup (backend/tests/test_iteration_publish.py)"]
    n10["test_invalid_github_lookup_cannot_be_treated_as_no_pr (backend/tests/test_iteration_publish.py)"]
    n11["DisposableProvider.required_checks_passed (backend/tests/test_iteration_supervisor.py)"]
    n12["test_git_reattaches_relocated_checkout_without_a_second_push (backend/tests/test_iteration_supervisor.py)"]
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
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/iteration_dispatch.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/iteration_publish.md"
    click n4 "../modules/iteration_supervisor.md"
    click n5 "../modules/iteration_supervisor.md"
    click n6 "../modules/test_iteration_publish.md"
    click n7 "../modules/test_iteration_publish.md"
    click n8 "../modules/test_iteration_publish.md"
    click n9 "../modules/test_iteration_publish.md"
    click n10 "../modules/test_iteration_publish.md"
    click n11 "../modules/test_iteration_supervisor.md"
    click n12 "../modules/test_iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 14 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `dispatch` | call | [iteration_dispatch](../modules/iteration_dispatch.md) | 1 |
| `_publish` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `main` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `execute` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `status` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `test_actual_git_push_uses_authorized_named_remote_across_restarts` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_missing_pr_readback_is_actionable` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_uses_supported_pr_shape_and_exact_draft_argv` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_current_base_uses_exact_remote_ref_lookup` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_invalid_github_lookup_cannot_be_treated_as_no_pr` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `DisposableProvider.required_checks_passed` | call | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 1 |
| `test_git_reattaches_relocated_checkout_without_a_second_push` | call | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | 1 |

> References: showing 12 of 13 logical references; 1 omitted by the 12-row generated summary limit.
