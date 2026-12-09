# SupplierQuotaService_record_measurement

**Entry point:** `supplier_quota_service.SupplierQuotaService.record_measurement`
**Modules involved:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Record what the agent's harness shows; create and link its subscription account on first use.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `time.as_utc`
3. `time.as_utc`
4. `time.as_utc`
5. `app_authority.internal_authority`
6. `supplier_run_service.SupplierRunService.after_measurement`
7. `supplier_run_service.SupplierRunService`
8. `app_authority.internal_authority`
9. `agent_service.actor_has_scope`

## Touches

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.record_measurement`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
