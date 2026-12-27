# Run

**Location:** `backend/tests/test_proxy_query_logs.py:687`
**Kind:** Class
**Bases:** —
**Module:** [test_proxy_query_logs](../modules/test_proxy_query_logs.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Run` in `backend/tests/test_proxy_query_logs.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `probes` | `list[Probe]` | *required* | — |
| `burst_statuses` | `set[str]` | *required* | — |
| `denied_status` | `str` | *required* | — |
| `stdout` | `str` | *required* | — |
| `stderr` | `str` | *required* | — |
| `files_with_marker` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `probe` | `(case: str, scheme: str, host: str) -> Probe` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Run (backend/tests/test_proxy_query_logs.py)"]
    n1["_assert_responses_and_log_fields (backend/tests/test_proxy_query_logs.py)"]
    n2["_run (backend/tests/test_proxy_query_logs.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/test_proxy_query_logs.md"
    click n1 "../modules/test_proxy_query_logs.md"
    click n2 "../modules/test_proxy_query_logs.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 | `burst_statuses`, `denied_status`, `files_with_marker`, `probes`, `stderr`, `stdout` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_assert_responses_and_log_fields` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
| `_run` | call | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | 1 |
| `_run` | type_reference | [test_proxy_query_logs](../modules/test_proxy_query_logs.md) | — |
