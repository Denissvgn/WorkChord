# CheckError

**Location:** `scripts/ci/run_backend_checks.py:22`
**Kind:** Class
**Bases:** `Exception`
**Module:** [run_backend_checks](../modules/run_backend_checks.md)

## Description

_Auto-generated from `CheckError` in `scripts/ci/run_backend_checks.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message, status = 2)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CheckError (scripts/ci/run_backend_checks.py)"]
    n1["Exception"]
    n2["check_paths (scripts/ci/run_backend_checks.py)"]
    n3["git (scripts/ci/run_backend_checks.py)"]
    n4["prepare_environment (scripts/ci/run_backend_checks.py)"]
    n5["run_checks (scripts/ci/run_backend_checks.py)"]
    n6["selected_paths (scripts/ci/run_backend_checks.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    n4 --> n0
    n5 --> n0
    n6 --> n0
    click n0 "../modules/run_backend_checks.md"
    click n2 "../modules/run_backend_checks.md"
    click n3 "../modules/run_backend_checks.md"
    click n4 "../modules/run_backend_checks.md"
    click n5 "../modules/run_backend_checks.md"
    click n6 "../modules/run_backend_checks.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [run_backend_checks](../modules/run_backend_checks.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Exception` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `check_paths` | call | [run_backend_checks](../modules/run_backend_checks.md) | 1 |
| `git` | call | [run_backend_checks](../modules/run_backend_checks.md) | 1 |
| `prepare_environment` | call | [run_backend_checks](../modules/run_backend_checks.md) | 2 |
| `run_checks` | call | [run_backend_checks](../modules/run_backend_checks.md) | 2 |
| `selected_paths` | call | [run_backend_checks](../modules/run_backend_checks.md) | 3 |
