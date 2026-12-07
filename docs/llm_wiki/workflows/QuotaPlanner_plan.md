# QuotaPlanner_plan

**Entry point:** `quota_planning.QuotaPlanner.plan`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [authority](../modules/authority.md), [quota_planning](../modules/quota_planning.md), [services_work_metrics](../modules/services_work_metrics.md), [supplier_quota_service](../modules/supplier_quota_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_dispatchability.requesting_dispatch_team`
2. `supplier_quota_service.read_access`
3. `services_work_metrics.working_today`
4. `authority.internal_authority`
5. `supplier_quota_service._amount`
6. `supplier_quota_service._amount`
7. `supplier_quota_service._amount`
8. `supplier_quota_service._amount`
9. `supplier_quota_service._amount`
10. `supplier_quota_service._amount`
11. `supplier_quota_service._amount`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [authority](../modules/authority.md)
- [quota_planning](../modules/quota_planning.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `quota_planning.QuotaPlanner.plan`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
