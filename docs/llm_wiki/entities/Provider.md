# Provider

**Location:** `backend/app/cli/iteration_publish.py:33`
**Kind:** Class
**Bases:** `Protocol`
**Module:** [iteration_publish](../modules/iteration_publish.md)

## Description

_Auto-generated from `Provider` in `backend/app/cli/iteration_publish.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `find_pull_request` | `(repository: str, branch: str) -> dict[str, Any] \| None` | — | — |
| `create_pull_request` | `(repository: str, branch: str, base: str, title: str, body: str) -> dict[str, Any]` | — | — |
| `push` | `(remote: str, branch: str, repository_root: Path, expected_head: str) -> None` | — | — |
| `verify_branch` | `(root: Path, record: dict, *, published: bool) -> None` | — | — |
| `current_base` | `(repository: str, base: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Provider (backend/app/cli/iteration_publish.py)"]
    n1["Protocol"]
    n2["publish (backend/app/cli/iteration_publish.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_publish.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_publish](../modules/iteration_publish.md) | 5 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Protocol` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `publish` | type_reference | [iteration_publish](../modules/iteration_publish.md) | — |
