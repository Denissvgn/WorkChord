# CapacityService_schedule_issues

**Entry point:** `capacity_service.CapacityService.schedule_issues`
**Modules involved:** [calendar_rules](../modules/calendar_rules.md), [capacity_service](../modules/capacity_service.md), [quota_planning](../modules/quota_planning.md), [services_work_metrics](../modules/services_work_metrics.md)

> Return aggregate constraints without exposing private work or changing existing plans.

``before`` is the ``commitments`` an earlier check of the same command recorded before a
publish. Saved commitments that already exceeded productive capacity on a date, and that
the publish does not increase there, then do not refuse it: they are reported as the
advisory ``committed_capacity_preexisting``. Overflow the publish adds still refuses.
``baseline_overrides`` maps task ids to the baseline dates a publish would save, so that
a preview checks the commitments the publish will check.

Days before today are never re-checked for committed overflow: a running iteration is
checked from today, an iteration that has not started from its start, and an ended
iteration on no day, so a late publish or correction is not refused for past days.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_work_metrics.working_today`
2. `calendar_rules.AnnualCalendars.for_iteration`
3. `quota_planning.QuotaPlanner.plan`
4. `quota_planning.QuotaPlanner`

## Touches

- [calendar_rules](../modules/calendar_rules.md)
- [capacity_service](../modules/capacity_service.md)
- [quota_planning](../modules/quota_planning.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `capacity_service.CapacityService.schedule_issues`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
