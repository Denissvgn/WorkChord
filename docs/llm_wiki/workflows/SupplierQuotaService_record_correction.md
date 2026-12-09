# SupplierQuotaService_record_correction

**Entry point:** `supplier_quota_service.SupplierQuotaService.record_correction`
**Modules involved:** [app_authority](../modules/app_authority.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `app_authority.internal_authority`
3. `supplier_run_service.SupplierRunService.refresh_estimates`
4. `supplier_run_service.SupplierRunService`
5. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.record_correction`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
