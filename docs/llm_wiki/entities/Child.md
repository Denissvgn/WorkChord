# Child

**Location:** `backend/tests/support/quota_world.py:354`
**Kind:** Class
**Bases:** —
**Module:** [quota_world](../modules/quota_world.md)

## Description

The command in a process of its own.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(world: World)` | — | — |
| `_next` | `()` | — | — |
| `command` | *(async)* `(at, *options, end = None, during = None)` | — | The result of one check, or nothing when the process ended. ``during`` is awaited before each answer. |
| `close` | `()` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Child (backend/tests/support/quota_world.py)"]
    n1["World.child (backend/tests/support/quota_world.py)"]
    n1 --> n0
    click n0 "../modules/quota_world.md"
    click n1 "../modules/quota_world.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [quota_world](../modules/quota_world.md) | 4 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `World.child` | call | [quota_world](../modules/quota_world.md) | 1 |
| `World.child` | type_reference | [quota_world](../modules/quota_world.md) | — |
