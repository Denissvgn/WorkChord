# iteration_hook_process Module

**Path:** `backend/app/cli/iteration_hook_process.py`

## Description

Supervise one local process group while the scheduling CLI holds its stdin open.

## Imports

| Source | Symbols |
|--------|---------|
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `select` | `select` |
| `signal` | `signal` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/cli/iteration_hook_process.py"]
    n1["backend/app/cli/iteration_hooks.py"]
    n1 --> n0
    click n0 "../modules/iteration_hook_process.md"
    click n1 "../modules/iteration_hooks.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [iteration_hooks](../modules/iteration_hooks.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `remove_container` | `(container, env)` | — | — |
| `supervise` | `(spec)` | — | — |
