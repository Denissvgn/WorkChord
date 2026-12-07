# SupplierRunService__ensure_charge

**Entry point:** `supplier_run_service.SupplierRunService._ensure_charge`
**Modules involved:** [execution_usage_service](../modules/execution_usage_service.md), [models_supplier_quota](../modules/models_supplier_quota.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `execution_usage_service.run_identity`
2. `models_supplier_quota.SupplierRunCharge`
3. `time.as_utc`
4. `time.as_utc`
5. `supplier_quota_service._amount`
6. `supplier_quota_service._json`
7. `time.as_utc`

## Touches

- [execution_usage_service](../modules/execution_usage_service.md)
- [models_supplier_quota](../modules/models_supplier_quota.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_run_service.SupplierRunService._ensure_charge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
