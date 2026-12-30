# GitHub

**Location:** `backend/tests/support/live_saved_work.py:49`
**Kind:** Class
**Bases:** `iteration_publish.GitHubCli`
**Module:** [live_saved_work](../modules/live_saved_work.md)

## Description

The real provider adapter: Git talks to a bare repository, and `gh` to pull requests in memory.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(bare, root)` | — | — |
| `ref` | `(name)` | — | — |
| `_command` | `(argv, **options)` | — | — |
| `_gh` | `(words, text)` | — | — |
| `open` | `(branch, number = 7, *, draft = True, state = 'OPEN')` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["GitHub (backend/tests/support/live_saved_work.py)"]
    n1["GitHubCli (backend/app/cli/iteration_publish.py)"]
    n2["LiveWorld._make_repository (backend/tests/support/live_saved_work.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/live_saved_work.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/live_saved_work.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [live_saved_work](../modules/live_saved_work.md) | 5 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `GitHubCli` | [iteration_publish](../modules/iteration_publish.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `LiveWorld._make_repository` | call | [live_saved_work](../modules/live_saved_work.md) | 1 |
