# SupplierRunService_record_attribution

**Entry point:** `supplier_run_service.SupplierRunService.record_attribution`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md)

> A trusted host reports the complete interval separately from the worker's own meter report.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `supplier_quota_service.require_admin`
2. `supplier_quota_service.lock_supplier_account`
3. `app_authority.internal_authority`
4. `supplier_quota_service.SupplierQuotaError`
5. `supplier_quota_service._json`
6. `supplier_quota_service.SupplierQuotaError`
7. `supplier_quota_service.SupplierQuotaError`
8. `supplier_quota_service._amount`
9. `supplier_quota_service._amount`
10. `supplier_quota_service._json`
11. `supplier_quota_service._amount`
12. `models_supplier_quota.SupplierWeightSample`
13. `supplier_capacity_service.SupplierCapacityService.refresh_weight`
14. `supplier_capacity_service.SupplierCapacityService`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_supplier_quota](../modules/models_supplier_quota.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService.record_attribution`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
