# SupplierQuotaService_create_account

**Entry point:** `supplier_quota_service.SupplierQuotaService.create_account`
**Modules involved:** [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `supplier_limit_service.require_person_admin`
2. `models_supplier_quota.SupplierAccount`
3. `models_supplier_quota.SupplierQuotaWindow`
4. `time.utc_now`
5. `models_supplier_quota.SupplierQuotaWindow`

## Touches

- [models_supplier_quota](../modules/models_supplier_quota.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.create_account`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
