# SupplierRunService_sweep

**Entry point:** `supplier_run_service.SupplierRunService.sweep`
**Modules involved:** [app_authority](../modules/app_authority.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `supplier_quota_service.lock_supplier_account`
3. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService.sweep`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
