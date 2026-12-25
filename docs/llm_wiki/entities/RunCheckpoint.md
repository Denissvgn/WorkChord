# RunCheckpoint

**Location:** `backend/app/cli/iteration_limits.py:384`
**Kind:** Class
**Bases:** —
**Module:** [iteration_limits](../modules/iteration_limits.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

Reference existing protected execution evidence without copying its credentials.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `actor` | `int` | *required* | — |
| `task` | `int` | *required* | — |
| `assignment` | `int` | *required* | — |
| `run` | `int` | *required* | — |
| `generation` | `int` | *required* | — |
| `version` | `int` | *required* | — |
| `brief_revision` | `int` | *required* | — |
| `head` | `str` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `save` | `(path: Path, gate: SubscriptionGate, *, operation: str) -> None` | — | — |
| `resume` | `(path: Path, gate: SubscriptionGate, decision: Callable[[], dict]) -> str` | — | Return the next readback step. A wake or elapsed lease never authorizes a write. |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["RunCheckpoint (backend/app/cli/iteration_limits.py)"]
    n1["test_resuming_never_replays_publication_or_adopts_another_claim (backend/tests/test_iteration_limits.py)"]
    n1 --> n0
    click n0 "../modules/iteration_limits.md"
    click n1 "../modules/test_iteration_limits.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_limits](../modules/iteration_limits.md) | 2 | `actor`, `assignment`, `brief_revision`, `generation`, `head`, `run`, `task`, `version` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `test_resuming_never_replays_publication_or_adopts_another_claim` | call | [test_iteration_limits](../modules/test_iteration_limits.md) | 1 |
