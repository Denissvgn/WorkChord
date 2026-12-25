# Guard

**Location:** `scripts/ci/run_early_signal.py:109`
**Kind:** Class
**Bases:** —
**Module:** [run_early_signal](../modules/run_early_signal.md)

## Description

Fail the session when a named test is missing, a case is skipped or too few ran.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(required, minimum)` | — | — |
| `pytest_collection_finish` | `(session)` | — | — |
| `pytest_runtest_logreport` | `(report)` | — | — |
| `pytest_sessionfinish` | `(session)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Guard (scripts/ci/run_early_signal.py)"]
    n1["run_session (scripts/ci/run_early_signal.py)"]
    n1 --> n0
    click n0 "../modules/run_early_signal.md"
    click n1 "../modules/run_early_signal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [run_early_signal](../modules/run_early_signal.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `run_session` | call | [run_early_signal](../modules/run_early_signal.md) | 1 |
