# Server

**Location:** `backend/tests/test_iteration_limits.py:22`
**Kind:** Class
**Bases:** —
**Module:** [test_iteration_limits](../modules/test_iteration_limits.md)

## Description

_Auto-generated from `Server` in `backend/tests/test_iteration_limits.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path)` | — | — |
| `record` | `(payload)` | — | — |
| `gate` | `()` | — | — |
| `ledger` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Server (backend/tests/test_iteration_limits.py)"]
    n1["Stand (backend/tests/test_quota_check_journal.py)"]
    n2["server (backend/tests/test_iteration_limits.py)"]
    n3["backend/tests/test_quota_check_journal.py"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/test_iteration_limits.md"
    click n1 "../modules/test_quota_check_journal.md"
    click n2 "../modules/test_iteration_limits.md"
    click n3 "../modules/test_quota_check_journal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_iteration_limits](../modules/test_iteration_limits.md) | 4 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Subclass | `Stand` | [test_quota_check_journal](../modules/test_quota_check_journal.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `server` | call | [test_iteration_limits](../modules/test_iteration_limits.md) | 1 |
| `test_quota_check_journal` | import | [test_quota_check_journal](../modules/test_quota_check_journal.md) | — |
