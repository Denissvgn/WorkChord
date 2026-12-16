# TaskService_move_task

**Entry point:** `task_service.TaskService.move_task`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [services_operating_teams](../modules/services_operating_teams.md), [snapshot_service](../modules/snapshot_service.md), [task_domain_service](../modules/task_domain_service.md), [task_service](../modules/task_service.md)

> Move a task subtree to an iteration, applying scoped project inheritance.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `not_found.NotFoundError`
2. `task_domain_service.require_owner`
3. `app_authority.require_project`
4. `app_authority.require_project`
5. `snapshot_service.SnapshotService`
6. `task_domain_service.nominal_day_hours`
7. `services_operating_teams.require_assignee`
8. `services_operating_teams.clear_planned_choice`
9. `outbound_webhook_service.emit_outbound_webhook_event`
10. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_service.TaskService.move_task`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
