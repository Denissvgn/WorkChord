# _Validity

**Location:** `backend/app/cli/iteration_coordinator.py:241`
**Kind:** Class
**Bases:** —
**Module:** [iteration_coordinator](../modules/iteration_coordinator.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `_Validity` in `backend/app/cli/iteration_coordinator.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `observed_at` | `datetime` | *required* | — |
| `expires_at` | `datetime \| None` | `None` | — |
| `max_age` | `timedelta \| None` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `includes` | `(now)` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["_Validity (backend/app/cli/iteration_coordinator.py)"]
    n1["_check_routing_preview (backend/app/cli/iteration_coordinator.py)"]
    n2["_require_fresh_runtime (backend/app/cli/iteration_coordinator.py)"]
    n3["capacity (backend/app/cli/iteration_coordinator.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/iteration_coordinator.md"
    click n1 "../modules/iteration_coordinator.md"
    click n2 "../modules/iteration_coordinator.md"
    click n3 "../modules/iteration_coordinator.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [iteration_coordinator](../modules/iteration_coordinator.md) | 1 | `expires_at`, `max_age`, `observed_at` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_check_routing_preview` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `_require_fresh_runtime` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
| `capacity` | call | [iteration_coordinator](../modules/iteration_coordinator.md) | 1 |
