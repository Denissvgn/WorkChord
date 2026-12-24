# test_subscription_learning Module

**Path:** `backend/tests/test_subscription_learning.py`

## Description

Bounds and evidence requirements for learning a subscription consumption rate.

## Imports

| Source | Symbols |
|--------|---------|
| `app.services.subscription_learning` | `Interval`, `estimate` |
| `app.services.supplier_capacity_service` | `median` |
| `decimal` | `Decimal` |

## Local dependency map

<!-- Auto-generated local dependency summary. Do not edit by hand. -->
```mermaid
flowchart LR
    n0["backend/app/services/subscription_learning.py"]
    n1["backend/app/services/supplier_capacity_service.py"]
    n2["backend/tests/test_subscription_learning.py"]
    n1 --> n0
    n2 --> n0
    n2 --> n1
    click n0 "../modules/subscription_learning.md"
    click n1 "../modules/supplier_capacity_service.md"
    click n2 "../modules/test_subscription_learning.md"
```

### Internal neighbors

| Direction | Module |
|---|---|
| Outbound | [subscription_learning](../modules/subscription_learning.md) |
| Outbound | [supplier_capacity_service](../modules/supplier_capacity_service.md) |

## Functions

| Function | Signature | Decorators | Description |
|----------|-----------|------------|-------------|
| `interval` | `(hours, delta, step = '1')` | — | — |
| `test_rounded_readings_do_not_double_the_planning_rate_on_one_more_tick` | `()` | — | — |
| `test_small_real_changes_can_be_learned_when_the_meter_can_resolve_them` | `()` | — | — |
| `test_exposure_includes_flat_intervals_and_limits_the_influence_of_one_run` | `()` | — | — |
