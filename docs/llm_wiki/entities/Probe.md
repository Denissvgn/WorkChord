# Probe

**Location:** `backend/tests/test_proxy_query_logs.py:483`
**Kind:** Class
**Bases:** —
**Module:** [test_proxy_query_logs](../modules/test_proxy_query_logs.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Probe` in `backend/tests/test_proxy_query_logs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `listener` | `Listener` | *required* | — |
| `case` | `str` | *required* | — |
| `number` | `int` | *required* | — |
| `status` | `str` | `''` | — |
| `location` | `str` | `''` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `path` | `() -> str` | `@property` | — |
| `marker` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Probe (backend/tests/test_proxy_query_logs.py)"]
    n1["_requests (backend/tests/test_proxy_query_logs.py)"]
    n2["_run (backend/tests/test_proxy_query_logs.py)"]
    n3["_send (backend/tests/test_proxy_query_logs.py)"]
    n4["Run.probe (backend/tests/test_proxy_query_logs.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/test_proxy_query_logs.md"
    click n1 "../modules/test_proxy_query_logs.md"
    click n2 "../modules/test_proxy_query_logs.md"
    click n3 "../modules/test_proxy_query_logs.md"
    click n4 "../modules/test_proxy_query_logs.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 2 | `case`, `listener`, `location`, `number`, `status` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_requests` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_run` | call | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 |
| `_send` | call | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 |
| `_send` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `Run.probe` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
