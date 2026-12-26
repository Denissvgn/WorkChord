# Listener

**Location:** `backend/tests/test_proxy_query_logs.py:471`
**Kind:** Class
**Bases:** —
**Module:** [test_proxy_query_logs](../modules/test_proxy_query_logs.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Listener` in `backend/tests/test_proxy_query_logs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `port` | `int` | *required* | — |
| `tls` | `bool` | *required* | — |
| `host` | `str` | *required* | — |
| `sni` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `scheme` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Listener (backend/tests/test_proxy_query_logs.py)"]
    n1["_burst (backend/tests/test_proxy_query_logs.py)"]
    n2["_cases (backend/tests/test_proxy_query_logs.py)"]
    n3["_exchange (backend/tests/test_proxy_query_logs.py)"]
    n4["_listeners (backend/tests/test_proxy_query_logs.py)"]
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
| [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 | `host`, `port`, `sni`, `tls` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_burst` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_cases` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_exchange` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_listeners` | call | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 4 |
| `_listeners` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
