# SupplierLimitService_list_allocations

**Entry point:** `supplier_limit_service.SupplierLimitService.list_allocations`
**Modules involved:** [app_authority](../modules/app_authority.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `supplier_quota_service.SupplierQuotaError`
3. `time.as_utc`
4. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_limit_service.SupplierLimitService.list_allocations`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
