# quota_capture_child Module

**Path:** `backend/tests/support/quota_capture_child.py`

## Description

quota-capture in a process of its own, which can wait or end at the replace of the capture file.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `subscription_sources` |
| `contextlib` | `contextmanager` |
| `io` | `io` |
| `multiprocessing` | `multiprocessing` |
| `os` | `os` |
| `tests.support.quota_check_child` | `printed` |
| `types` | `SimpleNamespace` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/subscription_sources.py"]
    n1["backend/tests/support/quota_capture_child.py"]
    n2["backend/tests/support/quota_check_child.py"]
    n3["backend/tests/test_quota_renewal.py"]
    n4["backend/tests/test_quota_window_end.py"]
    n1 --> n0
    n1 --> n2
    n3 --> n0
    n3 --> n1
    n4 --> n1
    n4 --> n3
    click n0 "../modules/subscription_sources.md"
    click n1 "../modules/quota_capture_child.md"
    click n2 "../modules/quota_check_child.md"
    click n3 "../modules/test_quota_renewal.md"
    click n4 "../modules/test_quota_window_end.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_quota_renewal](../modules/test_quota_renewal.md) |
| Inbound | [test_quota_window_end](../modules/test_quota_window_end.md) |
| Outbound | [subscription_sources](../modules/subscription_sources.md) |
| Outbound | [quota_check_child](../modules/quota_check_child.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [Capture](../entities/quota_capture_child_Capture.md) | 38 | — | — |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_capture` | `(connection, argv, event, now, stop)` | — | ``stop`` is ``hold`` (wait for the parent just before the replace), ``before`` or ``after`` (end there). |
| `capturing` | `(argv: list[str], event: bytes, now, stop: str \| None = None)` | `@contextmanager` | — |
