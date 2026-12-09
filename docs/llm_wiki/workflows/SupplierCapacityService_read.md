# SupplierCapacityService_read

**Entry point:** `supplier_capacity_service.SupplierCapacityService.read`
**Modules involved:** [app_authority](../modules/app_authority.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md), [time](../modules/time.md)

> Capacity per model and per agent, narrowed by account, catalog model or agent.

A worker (``access`` worker) reads only its own agent: its available hours and own allocation.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.utc_now`
3. `app_authority.AuthorityError`
4. `app_authority.internal_authority`
5. `supplier_quota_service.SupplierQuotaError`
6. `app_authority.internal_authority`
7. `app_authority.internal_authority`
8. `app_authority.internal_authority`

## Touches

- [app_authority](../modules/app_authority.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_capacity_service.SupplierCapacityService.read`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
