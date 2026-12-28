# Feed

**Location:** `backend/tests/test_quota_renewal.py:66`
**Kind:** Class
**Bases:** —
**Module:** [test_quota_renewal](../modules/test_quota_renewal.md)

## Description

The host that passes events to quota-capture at a chosen time.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(folder, monkeypatch, capsys, *, actor = 7, account = 8, harness = 'claude-code')` | — | — |
| `argv` | `(observed, *options, actor = None, account = None, harness = None, profile = None, path = None)` | — | — |
| `send` | `(packet, observed, *options, run = None, **target)` | — | The reason of a hold, or nothing. |
| `refuses` | `(reason, packet, observed, *options, **target)` | — | The event is refused and the file stays as it is. |
| `content` | `()` | — | — |
| `file` | `()` | — | — |
| `kept` | `()` | — | — |
| `renewed_at` | `()` | — | — |
| `read` | `(moment)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Feed (backend/tests/test_quota_renewal.py)"]
    n1["feed (backend/tests/test_quota_renewal.py)"]
    n1 --> n0
    click n0 "../modules/test_quota_renewal.md"
    click n1 "../modules/test_quota_renewal.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [test_quota_renewal](../modules/test_quota_renewal.md) | 9 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `feed` | call | [test_quota_renewal](../modules/test_quota_renewal.md) | 1 |
