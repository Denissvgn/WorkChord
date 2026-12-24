# SupplierCapacityService_samples

**Entry point:** `supplier_capacity_service.SupplierCapacityService.samples`
**Modules involved:** [subscription_learning](../modules/subscription_learning.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

> The latest point samples. Flat subscription intervals only contribute to exposure and bounds.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `subscription_learning.recent_intervals`
2. `supplier_quota_service._amount`
3. `time.as_utc`
4. `time.as_utc`
5. `supplier_quota_service._amount`

## Touches

- [subscription_learning](../modules/subscription_learning.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_capacity_service.SupplierCapacityService.samples`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
