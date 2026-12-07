# SupplierRunService_on_run_started

**Entry point:** `supplier_run_service.SupplierRunService.on_run_started`
**Modules involved:** [authority](../modules/authority.md), [execution_usage_service](../modules/execution_usage_service.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Start the run's charge: its estimate (subscription) or reservation (API) counts from now.

The run is refused, and its transaction rolled back, when its account
holds dispatch (subscription) or its allocation or total cannot take
the smallest reservation (API).

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `supplier_quota_service.lock_actors`
2. `authority.internal_authority`
3. `supplier_quota_service.lock_supplier_account`
4. `time.utc_now`
5. `supplier_limit_service.SupplierLimitService`
6. `execution_usage_service.run_identity`
7. `supplier_limit_service.SupplierLimitService.reserve`
8. `supplier_limit_service.SupplierLimitService.after_change`

## Touches

- [authority](../modules/authority.md)
- [execution_usage_service](../modules/execution_usage_service.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

Called when an agent run starts. It locks the actor, then the actor's supplier account; agents without an account, or with an inactive one, are unaffected. If the run has no charge yet, finished runs that are due are swept first, then the expected charge is computed from the model's weight and the task's remaining effort (capped at eight hours, else the account default) and `SupplierLimitService.reserve` sizes it to what the allocation and total have left. The run is refused, rolling back its transaction, when a subscription account holds dispatch or an API allocation or total cannot take the minimum reservation. One charge row per run identity is created, so the run is counted once.
