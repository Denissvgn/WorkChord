# Stand

**Location:** `backend/tests/test_quota_check_journal.py:37`
**Kind:** Class
**Bases:** `Server`
**Module:** [test_quota_check_journal](../modules/test_quota_check_journal.md)

## Description

The stand-in server with a ledger that is read newest first and holds a peer's readings.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(path)` | — | — |
| `show` | `(used, **more)` | — | — |
| `_enter` | `(actor, payload)` | — | — |
| `record` | `(payload)` | — | — |
| `ledger` | `()` | — | — |
| `peer` | `(used, at)` | — | Another agent of the account reports. |
| `run` | `(at = None, *, change = None, **options)` | — | — |
| `lose` | `(at, used = 50, *, answer_only = False)` | — | — |
| `journal` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Stand (backend/tests/test_quota_check_journal.py)"]
    n1["Server (backend/tests/test_iteration_limits.py)"]
    n2["stand (backend/tests/test_quota_check_journal.py)"]
    n0 --> n1
    n2 --> n0
    click n0 "../modules/test_quota_check_journal.md"
    click n1 "../modules/test_iteration_limits.md"
    click n2 "../modules/test_quota_check_journal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_quota_check_journal](../modules/test_quota_check_journal.md) | 9 | — |

### Structure

| Kind | Entity | Module |
|---|---|---|
| Base | `Server` | [test_iteration_limits](../modules/test_iteration_limits.md) |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `stand` | call | [test_quota_check_journal](../modules/test_quota_check_journal.md) | 1 |
