# SupplierQuotaService_record_measurement

**Entry point:** `supplier_quota_service.SupplierQuotaService.record_measurement`
**Modules involved:** [agent_service](../modules/agent_service.md), [app_authority](../modules/app_authority.md), [refusal_next_steps](../modules/refusal_next_steps.md), [supplier_quota_service](../modules/supplier_quota_service.md), [supplier_run_service](../modules/supplier_run_service.md), [time](../modules/time.md)

> Record what the authenticated agent's harness shows against its saved account.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `time.as_utc`
3. `time.as_utc`
4. `time.as_utc`
5. `supplier_run_service.SupplierRunService.after_measurement`
6. `supplier_run_service.SupplierRunService`
7. `time.as_utc`
8. `time.as_utc`
9. `app_authority.internal_authority`
10. `agent_service.actor_has_scope`
11. `refusal_next_steps.next_step_for`

## Touches

- [agent_service](../modules/agent_service.md)
- [app_authority](../modules/app_authority.md)
- [refusal_next_steps](../modules/refusal_next_steps.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `supplier_quota_service.SupplierQuotaService.record_measurement`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
