# TaskService_create

**Entry point:** `task_service.TaskService.create`
**Modules involved:** [app_authority](../modules/app_authority.md), [backlog_snapshot_service](../modules/backlog_snapshot_service.md), [commands](../modules/commands.md), [models_task](../modules/models_task.md), [not_found](../modules/not_found.md), [outbound_webhook_service](../modules/outbound_webhook_service.md), [services_operating_teams](../modules/services_operating_teams.md), [snapshot_service](../modules/snapshot_service.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_service](../modules/task_service.md)

> Create a new task.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_iterations`
2. `commands.lock_backlog_project`
3. `backlog_snapshot_service.BacklogSnapshotService`
4. `not_found.NotFoundError`
5. `app_authority.require_project`
6. `services_operating_teams.require_assignee`
7. `task_domain_service.nominal_day_hours`
8. `task_domain_service.normalize_effort`
9. `task_domain_service.require_owner`
10. `snapshot_service.SnapshotService`
11. `models_task.Task`
12. `task_brief_service.TaskBriefService.apply_brief`
13. `task_brief_service.TaskBriefService`
14. `models_task.TaskDependency`
15. `outbound_webhook_service.emit_outbound_webhook_event`
16. `commands.commit_or_flush`

## Touches

- [app_authority](../modules/app_authority.md)
- [backlog_snapshot_service](../modules/backlog_snapshot_service.md)
- [commands](../modules/commands.md)
- [models_task](../modules/models_task.md)
- [not_found](../modules/not_found.md)
- [outbound_webhook_service](../modules/outbound_webhook_service.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_service.TaskService.create`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
