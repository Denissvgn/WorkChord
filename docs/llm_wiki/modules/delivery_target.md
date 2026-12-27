# delivery_target Module

**Path:** `backend/tests/support/delivery_target.py`

## Description

A disposable deployment target and its four hooks, driven through one state file.

Run as a hook: ``delivery_target.py <target|maintenance|deploy|acceptance>`` with
TARGET_STATE naming the directory that stands for the target.

## Imports

| Source | Symbols |
|--------|---------|
| `base64` | `base64` |
| `cryptography.hazmat.primitives.asymmetric.ed25519` | `Ed25519PrivateKey` |
| `hashlib` | `hashlib` |
| `json` | `json` |
| `os` | `os` |
| `pathlib` | `Path` |
| `subprocess` | `subprocess` |
| `sys` | `sys` |
| `time` | `time` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/tests/support/delivery_target.py"]
    n1["backend/tests/test_iteration_release_target.py"]
    n1 --> n0
    click n0 "../modules/delivery_target.md"
    click n1 "../modules/test_iteration_release_target.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Inbound | [test_iteration_release_target](../modules/test_iteration_release_target.md) |

### External packages

| Language | Used packages | Undeclared packages |
|---|---:|---:|
| python | 1 | 0 |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `read` | `(root)` | — | — |
| `write` | `(root, state)` | — | — |
| `fence_refused` | `(offered, stored)` | — | Generations of two PM actors have no order, so another actor's fence is refused like an older one. |
| `main` | `(kind)` | — | — |
