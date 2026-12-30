# Verdict

**Location:** `backend/app/services/delivery_time_service.py:127`
**Kind:** Class
**Bases:** —
**Module:** [delivery_time_service](../modules/delivery_time_service.md)

**Decorators:** `@dataclass`

## Description

_Auto-generated from `Verdict` in `backend/app/services/delivery_time_service.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `recorded_at` | `datetime` | *required* | — |
| `outcome` | `str` | *required* | — |
| `versions` | `set[Optional[int]]` | `field(default_factory=set)` | — |

## Methods

| Method | Signature | Decorators | Description |
|--------|-----------|------------|-------------|
| `at` | `() -> datetime` | `@property` | — |

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Verdict (backend/app/services/delivery_time_service.py)"]
    n1["Facts.verdicts (backend/app/services/delivery_time_service.py)"]
    n1 --> n0
    click n0 "../modules/delivery_time_service.md"
    click n1 "../modules/delivery_time_service.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [delivery_time_service](../modules/delivery_time_service.md) | 1 | `outcome`, `recorded_at`, `versions` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `Facts.verdicts` | call | [delivery_time_service](../modules/delivery_time_service.md) | 1 |
| `Facts.verdicts` | type_reference | [delivery_time_service](../modules/delivery_time_service.md) | — |
