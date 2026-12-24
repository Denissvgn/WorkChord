# preloaded_cli Module

**Path:** `backend/tests/support/preloaded_cli.py`

## Description

Start iteration CLI fixture processes without paying interpreter start-up each time.

A fresh interpreter spends over a second importing the CLI, and one supervisor
test can start a dozen of them. ``PreloadedCli`` forks each process from a
``multiprocessing`` fork server that has already imported the CLI. Every call
still gets its own operating-system process with its own pipes, so killing it
loses all of its memory, exactly like a separately started process.

``InterpreterCli`` starts a fresh interpreter. At least one test keeps using it
so that the ordinary start-up path stays covered.

## Imports

| Source | Symbols |
|--------|---------|
| `__future__` | `annotations` |
| `_socket` | `_socket` |
| `app.config` | `get_settings` |
| `json` | `json` |
| `multiprocessing` | `multiprocessing` |
| `multiprocessing.connection` | `Connection` |
| `os` | `os` |
| `pathlib` | `Path` |
| `socket` | `socket` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `tests.support.iteration_cli_child` | `run` |
| `typing` | `Any` |
| `unittest.mock` | `patch` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/config.py"]
    n1["backend/tests/support/iteration_cli_child.py"]
    n2["backend/tests/support/preloaded_cli.py"]
    n3["backend/tests/test_iteration_supervisor.py"]
    n2 --> n0
    n2 --> n1
    n3 --> n0
    n3 --> n2
    click n0 "../modules/config.md"
    click n1 "../modules/iteration_cli_child.md"
    click n2 "../modules/preloaded_cli.md"
    click n3 "../modules/test_iteration_supervisor.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_supervisor](../modules/test_iteration_supervisor.md) |
| Outbound | [config](../modules/config.md) |
| Outbound | [iteration_cli_child](../modules/iteration_cli_child.md) |

## Classes

| Class | Line | Bases | Description |
|-------|------|-------|-------------|
| [PreloadedCli](../entities/PreloadedCli.md) | 60 | — | The part of the ``subprocess.Popen`` interface the supervisor fixture uses. |
| [InterpreterCli](../entities/InterpreterCli.md) | 96 | `subprocess.Popen` | The same fixture process started in a fresh interpreter. |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `_connect_unix_only` | `(sock: socket.socket, address: Any) -> None` | — | Reach the local fork server while a test's network guard is active. |
| `_run_child` | `(streams: list[Connection], environment: dict[str, str], argv: list[str], settings: dict[str, Any]) -> None` | — | — |
