# GitHubCli

**Location:** `backend/app/cli/iteration_publish.py:41`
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
| `current_base` | `(repository: str, base: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHubCli (backend/app/cli/iteration_publish.py)"]
    n1["_publish (backend/app/cli/iteration_publish.py)"]
    n2["main (backend/app/cli/iteration_publish.py)"]
    n3["test_actual_git_push_uses_authorized_named_remote_across_restarts (backend/tests/test_iteration_publish.py)"]
    n4["test_github_cli_missing_pr_readback_is_actionable (backend/tests/test_iteration_publish.py)"]
    n5["test_github_cli_uses_supported_pr_shape_and_exact_draft_argv (backend/tests/test_iteration_publish.py)"]
    n6["test_github_current_base_uses_exact_remote_ref_lookup (backend/tests/test_iteration_publish.py)"]
    n7["test_invalid_github_lookup_cannot_be_treated_as_no_pr (backend/tests/test_iteration_publish.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    n7 --> n0
    click n0 "../modules/iteration_publish.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_publish.md"
    click n3 "../modules/test_iteration_publish.md"
    click n4 "../modules/test_iteration_publish.md"
    click n5 "../modules/test_iteration_publish.md"
    click n6 "../modules/test_iteration_publish.md"
    click n7 "../modules/test_iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 7 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_publish` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `main` | call | [iteration_publish](../modules/iteration_publish.md) | 1 |
| `test_actual_git_push_uses_authorized_named_remote_across_restarts` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_missing_pr_readback_is_actionable` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_cli_uses_supported_pr_shape_and_exact_draft_argv` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_github_current_base_uses_exact_remote_ref_lookup` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
| `test_invalid_github_lookup_cannot_be_treated_as_no_pr` | call | [test_iteration_publish](../modules/test_iteration_publish.md) | 1 |
