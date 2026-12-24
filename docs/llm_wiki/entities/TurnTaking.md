# TurnTaking

**Location:** `backend/tests/support/database_shards.py:57`
**Kind:** Class
**Bases:** —
**Module:** [database_shards](../modules/database_shards.md)

## Description

Let the workers of one run share the machine, except during a ``runs_alone`` test.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(run_id)` | — | — |
| `pytest_runtest_protocol` | `(item)` | `@pytest.hookimpl(hookwrapper=True, tryfirst=True)` | — |
| `pytest_unconfigure` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TurnTaking (backend/tests/support/database_shards.py)"]
    n1["pytest_configure (backend/tests/support/database_shards.py)"]
    n1 --> n0
    click n0 "../modules/database_shards.md"
    click n1 "../modules/database_shards.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [database_shards](../modules/database_shards.md) | 3 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `pytest_configure` | call | [database_shards](../modules/database_shards.md) | 1 |
