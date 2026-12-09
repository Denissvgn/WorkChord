# DemoSink

**Location:** `backend/app/cli/demo_workspace.py:111`
**Kind:** Class
**Bases:** —
**Module:** [demo_workspace](../modules/demo_workspace.md)

## Description

Keeps each member's key in memory only, so the seed can acknowledge runtimes and then forgets them.

## Attributes

*No annotated attributes found.*

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `__init__` | `(fail_for: set[str]) -> None` | — | — |
| `deliver` | *(async)* `(*, credential_ref: str, actor_key: str, actor_name: str, api_key: str) -> str` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["DemoSink (backend/app/cli/demo_workspace.py)"]
    n1["_seed_team (backend/app/cli/demo_workspace.py)"]
    n1 --> n0
    click n0 "../modules/demo_workspace.md"
    click n1 "../modules/demo_workspace.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [demo_workspace](../modules/demo_workspace.md) | 2 | — |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_seed_team` | call | [demo_workspace](../modules/demo_workspace.md) | 1 |
