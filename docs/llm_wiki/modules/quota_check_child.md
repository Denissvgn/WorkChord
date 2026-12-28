# quota_check_child Module

**Path:** `backend/tests/support/quota_check_child.py`

## Description

The quota check in a process of its own. The parent answers its requests over a pipe.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_limits`, `iteration_publish` |
| `contextlib` | `redirect_stderr`, `redirect_stdout` |
| `datetime` | `datetime` |
| `httpx` | `httpx` |
| `io` | `io` |
| `os` | `os` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_limits.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/tests/support/quota_capture_child.py"]
    n3["backend/tests/support/quota_check_child.py"]
    n4["backend/tests/support/quota_world.py"]
    n0 --> n1
    n1 --> n0
    n2 --> n3
    n3 --> n0
    n3 --> n1
    n4 --> n0
    n4 --> n3
    click n0 "../modules/iteration_limits.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/quota_capture_child.md"
    click n3 "../modules/quota_check_child.md"
    click n4 "../modules/quota_world.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [quota_capture_child](../modules/quota_capture_child.md) |
| Inbound | [quota_world](../modules/quota_world.md) |
| Outbound | [iteration_limits](../modules/iteration_limits.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `at_time` | `(now) -> type[datetime]` | — | The name ``datetime`` of the command's module. ``now_utc`` looks it up at each call. |
| `answer` | `(request: httpx.Request, reply) -> httpx.Response` | — | — |
| `printed` | `(argv: list[str]) -> tuple[int, str, str]` | — | — |
| `_check` | `(connection, argv, now, environment, end)` | — | ``end`` is where the process stops: (``answer``, 1), or (``before`` or ``after``, number of the write). |
| `serve` | `(connection) -> None` | — | — |
