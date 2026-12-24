# resolve_quota_profiles

**Entry point:** `quota_planning.resolve_quota_profiles`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [app_authority](../modules/app_authority.md), [quota_planning](../modules/quota_planning.md), [supplier_capacity_service](../modules/supplier_capacity_service.md)

> The quota basis of each ``agent`` profile that has one; other profiles are left out.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `agent_dispatchability.profile_dispatchability`
3. `app_authority.internal_authority`
4. `supplier_capacity_service.planning_weights`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [app_authority](../modules/app_authority.md)
- [quota_planning](../modules/quota_planning.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)

## Behavior

This workflow starts at `quota_planning.resolve_quota_profiles`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
