# SupplierRunService__book_report

**Entry point:** `supplier_run_service.SupplierRunService._book_report`
**Modules involved:** [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.as_utc`
3. `time.as_utc`
4. `supplier_quota_service._amount`
5. `supplier_capacity_service.SupplierCapacityService.refresh_weight`
6. `supplier_capacity_service.SupplierCapacityService`

## Touches

- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService._book_report`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
