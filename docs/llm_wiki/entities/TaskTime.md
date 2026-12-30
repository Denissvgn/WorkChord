# TaskTime

**Location:** `backend/app/services/delivery_time_service.py:185`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

**Decorators:** `@dataclass`

## Description

The computed times of one task.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `task_id` | `int` | *required* | — |
| `entries` | `list[Entry]` | *required* | — |
| `waits` | `list[Entry]` | *required* | — |
| `open_waits` | `list[Entry]` | *required* | — |
| `missing` | `list[dict[str, Any]]` | *required* | — |
| `acceptance` | `dict[str, Any]` | *required* | — |
| `deployment` | `dict[str, Any]` | *required* | — |
| `has_pull_request` | `bool` | *required* | — |
| `submitted_at` | `Optional[datetime]` | *required* | — |
| `merged_at` | `Optional[datetime]` | *required* | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `history` | `() -> str` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["TaskTime (backend/app/services/delivery_time_service.py)"]
    n1["DeliveryTimeService._times (backend/app/services/delivery_time_service.py)"]
    n2["task_time (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/delivery_time_service.md"
    click n2 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 1 | `acceptance`, `deployment`, `entries`, `has_pull_request`, `merged_at`, `missing`, `open_waits`, `submitted_at`, `task_id`, `waits` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `DeliveryTimeService._times` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `task_time` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `task_time` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
