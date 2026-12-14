# SupplierRunService_on_run_started

**Entry point:** `supplier_run_service.SupplierRunService.on_run_started`
**Modules involved:** [app_authority](../modules/app_authority.md), [execution_usage_service](../modules/execution_usage_service.md), [quota_coverage](../modules/quota_coverage.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Start the run's charge: its estimate (subscription) or reservation (API) counts from now.

The run is refused, and its transaction rolled back, when its account
holds dispatch (subscription) or its allocation or total cannot take
the smallest reservation (API).

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `quota_coverage.require_coverage`
2. `app_authority.internal_authority`
3. `time.utc_now`
4. `supplier_limit_service.SupplierLimitService`
5. `execution_usage_service.run_identity`
6. `supplier_limit_service.SupplierLimitService.reserve`
7. `supplier_limit_service.SupplierLimitService.after_change`

## Touches

- [app_authority](../modules/app_authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [quota_coverage](../modules/quota_coverage.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService.on_run_started`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
