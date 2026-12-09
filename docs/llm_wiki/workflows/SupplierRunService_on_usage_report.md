# SupplierRunService_on_usage_report

**Entry point:** `supplier_run_service.SupplierRunService.on_usage_report`
**Modules involved:** [app_authority](../modules/app_authority.md), [execution_usage_service](../modules/execution_usage_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Book an accepted usage report of an API run once; a later revision books only the difference.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `execution_usage_service.run_identity`
3. `supplier_quota_service.lock_supplier_account`
4. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService.on_usage_report`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
