# app_reads Module

**Path:** `backend/tests/support/app_reads.py`

## Description

Let a scripted ``wait`` read the real application of a test, from the thread the command runs in.

## Imports

| Source | Symbols |
|--------|---------|
| `asyncio` | `asyncio` |
| `urllib.parse` | `urlsplit` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/app_reads.py"]
    n1["backend/tests/test_iteration_wake_server.py"]
    n1 --> n0
    click n0 "../modules/app_reads.md"
    click n1 "../modules/test_iteration_wake_server.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_wake_server](../modules/test_iteration_wake_server.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `read_application` | `(world, client, headers)` | — | Send each WorkChord read of ``world`` to the application, and note it like a scripted one. |
| `call` | *(async)* `(world, capsys, *argv, **options)` | — | — |
