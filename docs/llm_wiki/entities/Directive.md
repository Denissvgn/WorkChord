# Directive

**Location:** `backend/tests/test_proxy_query_logs.py:135`
**Kind:** Class
**Bases:** —
**Module:** [test_proxy_query_logs](../modules/test_proxy_query_logs.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Directive` in `backend/tests/test_proxy_query_logs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `name` | `str` | *required* | — |
| `arguments` | `list[str]` | *required* | — |
| `children` | `list[Directive] \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `walk` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Directive (backend/tests/test_proxy_query_logs.py)"]
    n1["_formats (backend/tests/test_proxy_query_logs.py)"]
    n2["_servers (backend/tests/test_proxy_query_logs.py)"]
    n3["parse (backend/tests/test_proxy_query_logs.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/test_proxy_query_logs.md"
    click n1 "../modules/test_proxy_query_logs.md"
    click n2 "../modules/test_proxy_query_logs.md"
    click n3 "../modules/test_proxy_query_logs.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 | `arguments`, `children`, `name` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_formats` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_servers` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `parse` | call | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 3 |
| `parse` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
