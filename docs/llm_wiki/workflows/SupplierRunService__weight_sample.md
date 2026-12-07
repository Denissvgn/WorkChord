# SupplierRunService__weight_sample

**Entry point:** `supplier_run_service.SupplierRunService._weight_sample`
**Modules involved:** [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Write the run's weight sample (Δ weekly percent ÷ run hours) when it was measured on its own.

Returns the run's measured share, or None with the reason kept on the charge.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.as_utc`
3. `supplier_quota_service._amount`
4. `supplier_quota_service._amount`
5. `supplier_quota_service._amount`
6. `models_supplier_quota.SupplierWeightSample`
7. `supplier_capacity_service.SupplierCapacityService.refresh_weight`
8. `supplier_capacity_service.SupplierCapacityService`

## Touches

- [models_supplier_quota](../modules/models_supplier_quota.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService._weight_sample`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
