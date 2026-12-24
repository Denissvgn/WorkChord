# QuotaPlanner__open_work

**Entry point:** `quota_planning.QuotaPlanner._open_work`
**Modules involved:** [app_authority](../modules/app_authority.md), [quota_planning](../modules/quota_planning.md), [retained_work](../modules/retained_work.md), [services_work_metrics](../modules/services_work_metrics.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `services_work_metrics.included_work_ids`
3. `retained_work.planning_hours`

## Touches

- [app_authority](../modules/app_authority.md)
- [quota_planning](../modules/quota_planning.md)
- [retained_work](../modules/retained_work.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `quota_planning.QuotaPlanner._open_work`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
