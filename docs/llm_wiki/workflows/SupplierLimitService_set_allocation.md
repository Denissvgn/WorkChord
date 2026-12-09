# SupplierLimitService_set_allocation

**Entry point:** `supplier_limit_service.SupplierLimitService.set_allocation`
**Modules involved:** [app_authority](../modules/app_authority.md), [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md)

> Set an API agent's share of the total; raising it needs a reason; the shares never exceed the total.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `supplier_quota_service.lock_actors`
2. `supplier_quota_service.lock_supplier_account`
3. `supplier_quota_service.SupplierQuotaError`
4. `supplier_quota_service.SupplierQuotaError`
5. `app_authority.internal_authority`
6. `supplier_quota_service._amount`
7. `supplier_quota_service.SupplierQuotaError`
8. `supplier_quota_service.SupplierQuotaError`
9. `supplier_quota_service._json`
10. `models_supplier_quota.SupplierCostAllocation`

## Touches

- [app_authority](../modules/app_authority.md)
- [models_supplier_quota](../modules/models_supplier_quota.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `supplier_limit_service.SupplierLimitService.set_allocation`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
