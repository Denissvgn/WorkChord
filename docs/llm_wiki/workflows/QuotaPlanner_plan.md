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

Builds the quota plan of an iteration for capacity reads and schedule checks. A capacity row is a quota row when its agent profile has a dispatchable agent drawing on an active supplier account and that agent's default model has a consumption weight; every other row plans by days. For each supplier model it projects the quota the account can still give before the iteration ends (current window remainder plus later instances, the last pro-rated, capped by API allocations), applies the iteration's model target share and the target utilization, and divides by the weight to get available hours, pooled across the model's quota rows.

Planned effort above that is `supplier_quota_overcommitted`; iterations sharing an account that together exceed a window instance get `supplier_quota_shared_overcommit`. Work dated in the current window that needs more than is left yields advisory `supplier_quota_drift`, and an unreadable quota yields advisory `supplier_quota_unknown`; advisory findings never refuse a schedule. The plan writes nothing.
