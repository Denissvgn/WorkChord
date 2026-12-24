# iteration_cli_child Module

**Path:** `backend/tests/support/iteration_cli_child.py`

## Description

Disposable pipe adapters for the installed iteration CLI subprocess.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `app.cli` | `iteration_publish`, `iteration_supervisor` |
| `app.cli.iteration_ci` | `Hold` |
| `datetime` | `datetime`, `timedelta` |
| `httpx` | `httpx` |
| `json` | `json` |
| `pathlib` | `Path` |
| `runpy` | `runpy` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_ci.py"]
    n1["backend/app/cli/iteration_publish.py"]
    n2["backend/app/cli/iteration_supervisor.py"]
    n3["backend/tests/support/iteration_cli_child.py"]
    n4["backend/tests/support/preloaded_cli.py"]
    n1 --> n0
    n1 --> n2
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n1
    n3 --> n2
    n4 --> n3
    click n0 "../modules/iteration_ci.md"
    click n1 "../modules/iteration_publish.md"
    click n2 "../modules/iteration_supervisor.md"
    click n3 "../modules/iteration_cli_child.md"
    click n4 "../modules/preloaded_cli.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [preloaded_cli](../modules/preloaded_cli.md) |
| Outbound | [iteration_ci](../modules/iteration_ci.md) |
| Outbound | [iteration_publish](../modules/iteration_publish.md) |
| Outbound | [iteration_supervisor](../modules/iteration_supervisor.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `run` | `(now, github_adapter, read_delays, intent_delay)` | — | Execute the installed entry point with disposable-system I/O over pipes. |
