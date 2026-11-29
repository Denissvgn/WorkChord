# HookRun

**Location:** `backend/app/cli/iteration_hooks.py:31`
**Kind:** Class
**Bases:** —
**Module:** [iteration_hooks](../modules/iteration_hooks.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `HookRun` in `backend/app/cli/iteration_hooks.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `root` | `Path` | *required* | — |
| `state` | `Path` | *required* | — |
| `evidence` | `Path` | *required* | — |
| `host` | `dict` | *required* | — |
| `head` | `str` | *required* | — |
| `base` | `str` | *required* | — |
| `tree` | `str` | *required* | — |
| `target` | `str` | *required* | — |
| `branch` | `str` | *required* | — |
| `env` | `dict[str, str]` | *required* | — |
| `limit` | `int` | *required* | — |
| `wait` | `int` | *required* | — |
| `runner` | `dict[str, str]` | *required* | — |
| `ci` | `str \| None` | `None` | — |
| `stop` | `threading.Event` | `field(default_factory=threading.Event)` | — |
| `budget_fd` | `int` | `-1` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `scratch` | `()` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["HookRun (backend/app/cli/iteration_hooks.py)"]
    n1["run_hooks (backend/app/cli/iteration_hooks.py)"]
    n1 --> n0
    click n0 "../modules/iteration_hooks.md"
    click n1 "../modules/iteration_hooks.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_hooks](../modules/iteration_hooks.md) | 1 | `base`, `branch`, `budget_fd`, `ci`, `env`, `evidence`, `head`, `host`, `limit`, `root`, `runner`, `state` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `run_hooks` | call | [iteration_hooks](../modules/iteration_hooks.md) | 1 |
