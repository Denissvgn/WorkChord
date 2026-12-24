# InterpreterCli

**Location:** `backend/tests/support/preloaded_cli.py:96`
**Kind:** Class
**Bases:** `subprocess.Popen`
**Module:** [preloaded_cli](../modules/preloaded_cli.md)

## Description

The same fixture process started in a fresh interpreter.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(settings: dict[str, Any], argv: list[str]) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["InterpreterCli (backend/tests/support/preloaded_cli.py)"]
    n1["subprocess.Popen"]
    n2["backend/tests/test_iteration_supervisor.py"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/preloaded_cli.md"
    click n2 "../modules/test_iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [preloaded_cli](../modules/preloaded_cli.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `subprocess.Popen` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_iteration_supervisor` | import | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) | — |
