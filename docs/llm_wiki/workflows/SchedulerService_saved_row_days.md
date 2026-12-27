# SchedulerService_saved_row_days

**Entry point:** `scheduler_service.SchedulerService.saved_row_days`
**Modules involved:** [capacity_adjustments](../modules/capacity_adjustments.md), [capacity_service](../modules/capacity_service.md), [quota_planning](../modules/quota_planning.md), [scheduler_service](../modules/scheduler_service.md), [services_work_metrics](../modules/services_work_metrics.md)

> Every row's tasks and the working days their saved dates hold, by the capacity the rows have now.

``tasks`` are the iteration's loaded task tree: its roots, or any list that reaches every task.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `services_work_metrics.effective_work_flags`
2. `capacity_service.CapacityService.coverage_and_absences`
3. `capacity_service.CapacityService`
4. `capacity_adjustments.load_dated_availability`
5. `quota_planning.QuotaPlanner.quota_rows`
6. `quota_planning.QuotaPlanner`

## Touches

- [capacity_adjustments](../modules/capacity_adjustments.md)
- [capacity_service](../modules/capacity_service.md)
- [quota_planning](../modules/quota_planning.md)
- [scheduler_service](../modules/scheduler_service.md)
- [services_work_metrics](../modules/services_work_metrics.md)

## Behavior

This workflow starts at `scheduler_service.SchedulerService.saved_row_days`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
