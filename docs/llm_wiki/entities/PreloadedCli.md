# PreloadedCli

**Location:** `backend/tests/support/preloaded_cli.py:60`
**Kind:** Class
**Bases:** —
**Module:** [preloaded_cli](../modules/preloaded_cli.md)

## Description

The part of the ``subprocess.Popen`` interface the supervisor fixture uses.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(settings: dict[str, Any], argv: list[str]) -> None` | — | — |
| `poll` | `() -> int \| None` | — | — |
| `kill` | `() -> None` | — | — |
| `wait` | `(timeout: float \| None = None) -> int` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["PreloadedCli (backend/tests/support/preloaded_cli.py)"]
    n1["backend/tests/test_iteration_supervisor.py"]
    n1 --> n0
    click n0 "../modules/preloaded_cli.md"
    click n1 "../modules/test_iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [preloaded_cli](../modules/preloaded_cli.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_iteration_supervisor` | import | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | — |
