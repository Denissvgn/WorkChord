# SampleRun

**Location:** `scripts/ci/tests/test_early_signal.py:47`
**Kind:** Class
**Bases:** —
**Module:** [test_early_signal](../modules/test_early_signal.md)

## Description

Run the signal on a one-file checkout of its own.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `signal` | `(source, required = NAMED, admin_url = ADMIN_URL, minimum = None)` | — | — |
| `assert_refused` | `(source, message, **options)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["SampleRun (scripts/ci/tests/test_early_signal.py)"]
    n1["IncompleteSignal (scripts/ci/tests/test_early_signal.py)"]
    n2["MinimumCases (scripts/ci/tests/test_early_signal.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_early_signal.md"
    click n1 "../modules/test_early_signal.md"
    click n2 "../modules/test_early_signal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_early_signal](../modules/test_early_signal.md) | 2 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `IncompleteSignal` | [test_early_signal](../modules/test_early_signal.md) |
| Subclass | `MinimumCases` | [test_early_signal](../modules/test_early_signal.md) |
