# SupplierQuotaService_update_account

**Entry point:** `supplier_quota_service.SupplierQuotaService.update_account`
**Modules involved:** [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `app_authority.internal_authority`
3. `quota_coverage.guard_account_removal`
4. `supplier_limit_service.require_person_admin`

## Touches

- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.update_account`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
