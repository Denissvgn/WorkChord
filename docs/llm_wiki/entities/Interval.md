# Interval

**Location:** `backend/app/services/subscription_learning.py:26`
**Kind:** Class
**Bases:** —
**Module:** [subscription_learning](../modules/subscription_learning.md)

**Decorators:** `@dataclass(frozen=True)`

## Description

_Auto-generated from `Interval` in `backend/app/services/subscription_learning.py`._

## Attributes

| Name | Type | Default | Description |
|------|------|---------|-------------|
| `hours` | `Decimal` | *required* | — |
| `delta` | `Decimal` | *required* | — |
| `resolution` | `Decimal` | *required* | — |

## Methods

*No declared methods.*

## Relationships

<!-- Auto-generated relationship summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["Interval (backend/app/services/subscription_learning.py)"]
    n1["estimate (backend/app/services/subscription_learning.py)"]
    n2["recent_intervals (backend/app/services/subscription_learning.py)"]
    n3["interval (backend/tests/test_subscription_learning.py)"]
    n1 --> n0
    n2 --> n0
    n3 --> n0
    click n0 "../modules/subscription_learning.md"
    click n1 "../modules/subscription_learning.md"
    click n2 "../modules/subscription_learning.md"
    click n3 "../modules/test_subscription_learning.md"
```

### Summary

| Module | Methods | Attributes |
|---|---:|---|
| [subscription_learning](../modules/subscription_learning.md) | 0 | `delta`, `hours`, `resolution` |

### References

| Reference | Kind | Source | Call sites |
|---|---|---|---:|
| `estimate` | type_reference | [subscription_learning](../modules/subscription_learning.md) | — |
| `recent_intervals` | call | [subscription_learning](../modules/subscription_learning.md) | 1 |
| `interval` | call | [test_subscription_learning](../modules/test_subscription_learning.md) | 1 |
