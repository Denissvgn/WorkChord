# ReleaseGitHub

**Location:** `backend/app/cli/iteration_release.py:177`
**Kind:** Class
**Bases:** —
**Module:** [iteration_release](../modules/iteration_release.md)

## Description

Release reads and writes through the host's authenticated gh.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `()` | — | — |
| `current_base` | `(repository: str, base: str) -> str` | — | — |
| `target_contains` | `(repository: str, revision: str, target: str) -> bool` | — | — |
| `_api` | `(path: str, *, method: str = 'GET', payload: dict \| None = None)` | — | — |
| `commit_checks` | `(repository: str, commit: str) -> dict[str, str]` | — | — |
| `file_bytes` | `(repository: str, commit: str, path: str) -> bytes` | — | — |
| `changed_files` | `(repository: str, base: str, head: str) -> set[str]` | — | — |
| `tag` | `(repository: str, tag: str) -> dict \| None` | — | — |
| `create_tag` | `(repository: str, tag: str, commit: str, message: str) -> None` | — | — |
| `_release` | `(row)` | `@staticmethod` | — |
| `release` | `(repository: str, tag: str) -> dict \| None` | — | — |
| `create_release` | `(repository: str, tag: str, name: str, notes: str) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ReleaseGitHub (backend/app/cli/iteration_release.py)"]
    n1["deliver (backend/app/cli/iteration_delivery.py)"]
    n2["_clients (backend/app/cli/iteration_release.py)"]
    n3["test_github_adapter_reads_checks_tags_and_releases (backend/tests/test_iteration_release.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_release.md"
    click n1 "../modules/iteration_delivery.md"
    click n2 "../modules/iteration_release.md"
    click n3 "../modules/test_iteration_release.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_release](../modules/iteration_release.md) | 12 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `deliver` | call | [iteration_delivery](../modules/iteration_delivery.md) | 1 |
| `_clients` | call | [iteration_release](../modules/iteration_release.md) | 1 |
| `test_github_adapter_reads_checks_tags_and_releases` | call | [test_iteration_release](../modules/test_iteration_release.md) | 1 |
