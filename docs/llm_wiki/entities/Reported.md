# Reported

**Location:** `backend/app/services/delivery_time_service.py:55`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

**Decorators:** `@dataclass`

## Description

Everything stated about one reported key. The order of the statements does not matter.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `fixed` | `dict[str, Any]` | `field(default_factory=dict)` | — |
| `stated` | `dict[str, set]` | `field(default_factory=lambda: {name: set() for name in _STATED})` | — |
| `reported_by` | `Optional[dict[str, Any]]` | `None` | — |
| `received_at` | `Optional[datetime]` | `None` | — |
| `voided_by` | `Optional[dict[str, Any]]` | `None` | — |
| `voided_at` | `Optional[datetime]` | `None` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `news` | `(item: dict[str, Any]) -> bool` | — | — |
| `contradicts` | `(item: dict[str, Any]) -> bool` | — | — |
| `add` | `(item: dict[str, Any]) -> None` | — | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Reported (backend/app/services/delivery_time_service.py)"]
    n1["DeliveryTimeService.record (backend/app/services/delivery_time_service.py)"]
    n2["Recorded._add_report (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/delivery_time_service.md"
    click n2 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 3 | `fixed`, `received_at`, `reported_by`, `stated`, `voided_at`, `voided_by` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `DeliveryTimeService.record` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `Recorded._add_report` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
