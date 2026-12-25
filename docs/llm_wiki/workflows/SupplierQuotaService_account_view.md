# SupplierQuotaService_account_view

**Entry point:** `supplier_quota_service.SupplierQuotaService.account_view`
**Modules involved:** [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.utc_now`
3. `supplier_limit_service.SupplierLimitService.hold_ends`
4. `supplier_limit_service.SupplierLimitService`
5. `supplier_run_service.SupplierRunService.flag_counts`
6. `supplier_run_service.SupplierRunService`
7. `supplier_limit_service.SupplierLimitService.view`
8. `supplier_limit_service.SupplierLimitService`

## Touches

- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.account_view`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
