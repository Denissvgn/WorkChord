# Unread

**Location:** `backend/app/services/delivery_time.py:101`
**Kind:** Class
**Bases:** —
**Module:** [services_delivery_time](../modules/services_delivery_time.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

A stage whose provider facts could not be read, and how many workflow runs that leaves.

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `stage` | `str` | *required* | — |
| `code` | `str` | *required* | — |
| `runs` | `Optional[int]` | `None` | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Unread (backend/app/services/delivery_time.py)"]
    n1["missing_stages (backend/app/services/delivery_time.py)"]
    n2["task_time (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    n2 --> n0
    click n0 "../modules/services_delivery_time.md"
    click n1 "../modules/services_delivery_time.md"
    click n2 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [services_delivery_time](../modules/services_delivery_time.md) | 0 | `code`, `runs`, `stage` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `missing_stages` | type_reference | [services_delivery_time](../modules/services_delivery_time.md) | — |
| `task_time` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
