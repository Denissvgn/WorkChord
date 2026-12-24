# WorkerPlans

**Location:** `backend/tests/support/database_shards.py:85`
**Kind:** Class
**Bases:** —
**Module:** [database_shards](../modules/database_shards.md)

## Description

Collect the plan of each worker; registered only when pytest-xdist runs workers.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(shard)` | — | — |
| `pytest_testnodedown` | `(node, error)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["WorkerPlans (backend/tests/support/database_shards.py)"]
    n1["pytest_configure (backend/tests/support/database_shards.py)"]
    n1 --> n0
    click n0 "../modules/database_shards.md"
    click n1 "../modules/database_shards.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [database_shards](../modules/database_shards.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `pytest_configure` | call | [database_shards](../modules/database_shards.md) | 1 |
