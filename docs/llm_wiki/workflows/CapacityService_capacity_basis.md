# CapacityService_capacity_basis

**Entry point:** `capacity_service.CapacityService.capacity_basis`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [app_authority](../modules/app_authority.md), [capacity_service](../modules/capacity_service.md), [quota_planning](../modules/quota_planning.md), [supplier_capacity_service](../modules/supplier_capacity_service.md), [supplier_quota_service](../modules/supplier_quota_service.md)

> Whether the profile's rows plan by days or by supplier quota, and the quota they draw on.

Quota rows lay out their days at their pace only; the day totals of this
projection are not their capacity (``capacity_basis: supplier_quota``).

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `quota_planning.resolve_quota_profiles`
2. `agent_dispatchability.requesting_dispatch_team`
3. `supplier_quota_service.read_access`
4. `supplier_quota_service.quota_observation`
5. `app_authority.internal_authority`
6. `supplier_capacity_service.SupplierCapacityService.agent_capacity`
7. `supplier_capacity_service.SupplierCapacityService`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [app_authority](../modules/app_authority.md)
- [capacity_service](../modules/capacity_service.md)
- [quota_planning](../modules/quota_planning.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)
- [supplier_quota_service](../modules/supplier_quota_service.md)

## Behavior

This workflow starts at `capacity_service.CapacityService.capacity_basis`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
