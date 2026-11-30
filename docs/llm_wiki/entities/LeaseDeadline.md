# LeaseDeadline

**Location:** `backend/app/cli/iteration_supervisor.py:119`
**Kind:** Class
**Bases:** —
**Module:** [iteration_supervisor](../modules/iteration_supervisor.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `LeaseDeadline` in `backend/app/cli/iteration_supervisor.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `expiry` | `str` | *required* | — |
| `server_time` | `datetime` | *required* | — |
| `sampled_at` | `float \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `remaining` | `() -> timedelta` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["LeaseDeadline (backend/app/cli/iteration_supervisor.py)"]
    n1["Journal.lease_deadline (backend/app/cli/iteration_supervisor.py)"]
    n2["ServerSample.deadline (backend/app/cli/iteration_supervisor.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/iteration_supervisor.md"
    click n1 "../modules/iteration_supervisor.md"
    click n2 "../modules/iteration_supervisor.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_supervisor](../modules/iteration_supervisor.md) | 1 | `expiry`, `sampled_at`, `server_time` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Journal.lease_deadline` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
| `ServerSample.deadline` | call | [iteration_supervisor](../modules/iteration_supervisor.md) | 1 |
