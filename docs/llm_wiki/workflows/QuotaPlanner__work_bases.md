# QuotaPlanner__work_bases

**Entry point:** `quota_planning.QuotaPlanner._work_bases`
**Modules involved:** [agent_dispatchability](../modules/agent_dispatchability.md), [app_authority](../modules/app_authority.md), [quota_coverage](../modules/quota_coverage.md), [quota_planning](../modules/quota_planning.md), [services_operating_teams](../modules/services_operating_teams.md), [supplier_capacity_service](../modules/supplier_capacity_service.md)

> Resolve selected pairs in batches. A stale selection never falls back to its sibling.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_dispatchability.profile_dispatchability`
2. `quota_coverage.coverage_by_actor`
3. `app_authority.internal_authority`
4. `supplier_capacity_service.planning_weights`
5. `services_operating_teams.resolve_project_team`

## Touches

- [agent_dispatchability](../modules/agent_dispatchability.md)
- [app_authority](../modules/app_authority.md)
- [quota_coverage](../modules/quota_coverage.md)
- [quota_planning](../modules/quota_planning.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [supplier_capacity_service](../modules/supplier_capacity_service.md)

## Behavior

This workflow starts at `quota_planning.QuotaPlanner._work_bases`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
