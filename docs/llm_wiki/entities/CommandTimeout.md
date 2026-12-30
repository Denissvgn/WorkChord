# CommandTimeout

**Location:** `scripts/ci/ci_runtime.py:29`
**Kind:** Class
**Bases:** `RuntimeError`
**Module:** [ci_runtime](../modules/ci_runtime.md)

## Description

An execution deadline was reached. The runner records timed_out before cleaning up its owned process group.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(message, limit)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["CommandTimeout (scripts/ci/ci_runtime.py)"]
    n1["RuntimeError"]
    n2["RunReceipt.check_budget (scripts/ci/ci_runtime.py)"]
    n3["RunReceipt.run (scripts/ci/ci_runtime.py)"]
    n0 --> n1
    n2 --> n0
    n3 --> n0
    click n0 "../modules/ci_runtime.md"
    click n2 "../modules/ci_runtime.md"
    click n3 "../modules/ci_runtime.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [ci_runtime](../modules/ci_runtime.md) | 1 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `RuntimeError` | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `RunReceipt.check_budget` | call | [ci_runtime](../modules/ci_runtime.md) | 1 |
| `RunReceipt.run` | call | [ci_runtime](../modules/ci_runtime.md) | 1 |
