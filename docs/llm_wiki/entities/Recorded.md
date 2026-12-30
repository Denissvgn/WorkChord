# Recorded

**Location:** `backend/app/services/delivery_time_service.py:83`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

**Decorators:** `@dataclass`

## Description

The recorded stage facts of one task.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `reports` | `dict[tuple, Reported]` | `field(default_factory=dict)` | — |
| `report_entries` | `int` | `0` | — |
| `answers` | `dict[int, dict[str, Any]]` | `field(default_factory=dict)` | — |
| `commits` | `dict[str, dict[str, Any]]` | `field(default_factory=dict)` | — |
| `contains` | `dict[tuple[int, str], bool]` | `field(default_factory=dict)` | — |
| `unread` | `dict[str, list[dict[str, Any]]]` | `field(default_factory=dict)` | — |
| `failed_runs` | `dict[str, list[list[int]]]` | `field(default_factory=dict)` | — |
| `covered_at` | `dict[str, tuple]` | `field(default_factory=dict)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `add` | `(event) -> None` | — | — |
| `_add_report` | `(event, payload) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Recorded (backend/app/services/delivery_time_service.py)"]
    n1["_PullReads.__init__ (backend/app/services/delivery_time_github.py)"]
    n2["_tasks_per_pull (backend/app/services/delivery_time_github.py)"]
    n3["DeliveryTimeService._recorded (backend/app/services/delivery_time_service.py)"]
    n4["DeliveryTimeService.recorded (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    n4 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/delivery_time_github.md"
    click n2 "../modules/delivery_time_github.md"
    click n3 "../modules/delivery_time_service.md"
    click n4 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 2 | `answers`, `commits`, `contains`, `covered_at`, `failed_runs`, `report_entries`, `reports`, `unread` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `_PullReads.__init__` | type_reference | [delivery_time_github](../modules/delivery_time_github.md) | — |
| `_tasks_per_pull` | type_reference | [delivery_time_github](../modules/delivery_time_github.md) | — |
| `DeliveryTimeService._recorded` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `DeliveryTimeService._recorded` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
| `DeliveryTimeService.recorded` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
