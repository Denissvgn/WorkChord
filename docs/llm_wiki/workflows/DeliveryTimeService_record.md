# DeliveryTimeService_record

**Entry point:** `delivery_time_service.DeliveryTimeService.record`
**Modules involved:** [commands](../modules/commands.md), [delivery_time_service](../modules/delivery_time_service.md), [schemas_delivery_time](../modules/schemas_delivery_time.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Record what an adapter or agent knows about a task's stages, or void reported entries.

A repeated report adds nothing. The key names the system that did the work, so another
client that reports the same job adds nothing either.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `time.utc_now`
3. `time.as_utc`
4. `commands.PlanningConflict`
5. `commands.PlanningConflict`
6. `commands.PlanningConflict`
7. `task_service.TaskService.record_task_event`
8. `task_service.TaskService`
9. `schemas_delivery_time.DeliveryStagesReceipt`

## Touches

- [commands](../modules/commands.md)
- [delivery_time_service](../modules/delivery_time_service.md)
- [schemas_delivery_time](../modules/schemas_delivery_time.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_time_service.DeliveryTimeService.record`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
