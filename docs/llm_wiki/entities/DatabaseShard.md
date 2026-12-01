# DatabaseShard

**Location:** `backend/tests/support/database_shards.py:27`
**Kind:** Class
**Bases:** —
**Module:** [database_shards](../modules/database_shards.md)

## Description

_Auto-generated from `DatabaseShard` in `backend/tests/support/database_shards.py`._

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(name, output)` | — | — |
| `pytest_collection_modifyitems` | `(config, items)` | `@pytest.hookimpl(hookwrapper=True, tryfirst=True)` | — |
| `pytest_runtest_logfinish` | `(nodeid)` | — | — |
| `pytest_sessionfinish` | `(session, exitstatus)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DatabaseShard (backend/tests/support/database_shards.py)"]
    n1["pytest_configure (backend/tests/support/database_shards.py)"]
    n1 --> n0
    click n0 "../modules/database_shards.md"
    click n1 "../modules/database_shards.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [database_shards](../modules/database_shards.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `pytest_configure` | call | [database_shards](../modules/database_shards.md) | 1 |
