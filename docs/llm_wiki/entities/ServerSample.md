# ServerSample

**Location:** `backend/app/cli/iteration_supervisor.py:131`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `ServerSample` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `time` | `datetime` | *required* | — |
| `sent_at` | `float` | *required* | — |
| `received_at` | `float` | *required* | — |
| `host_time` | `datetime \| None` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `deadline` | `(expiry)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["ServerSample (backend/app/cli/iteration_supervisor.py)"]
    n1["_work_decision (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 1 | `host_time`, `received_at`, `sent_at`, `time` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_work_decision` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
