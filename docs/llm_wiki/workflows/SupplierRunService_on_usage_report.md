# SupplierRunService_on_usage_report

**Entry point:** `supplier_run_service.SupplierRunService.on_usage_report`
**Modules involved:** [authority](../modules/authority.md), [execution_usage_service](../modules/execution_usage_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Book an accepted usage report of an API run once; a later revision books only the difference.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `authority.internal_authority`
2. `execution_usage_service.run_identity`
3. `supplier_quota_service.lock_supplier_account`
4. `time.utc_now`

## Touches

- [authority](../modules/authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

Books an accepted usage report of an API run once. It finds the run's charge (or the actor's account), locks the account and ignores subscription accounts, whose quota is measured by the agent. Reports at or below the last booked sequence are ignored; otherwise the report is converted to the account currency (reported cost, else the single active model card's list prices, else the report's own pricing basis) and booked, with a later revision booking only the difference. Estimates are refreshed, due runs are swept and limit notices re-evaluated under the same lock.
