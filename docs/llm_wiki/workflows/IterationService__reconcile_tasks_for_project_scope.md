# IterationService__reconcile_tasks_for_project_scope

**Entry point:** `iteration_service.IterationService._reconcile_tasks_for_project_scope`
**Modules involved:** [iteration_service](../modules/iteration_service.md), [query_limits](../modules/query_limits.md), [services_operating_teams](../modules/services_operating_teams.md), [snapshot_service](../modules/snapshot_service.md), [task_domain_service](../modules/task_domain_service.md), [task_service](../modules/task_service.md)

> Apply or validate task project links when iteration scope changes.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `query_limits.CollectionLimitExceededError`
2. `snapshot_service.SnapshotService`
3. `task_service.TaskService`
4. `services_operating_teams.require_assignee`
5. `task_domain_service.require_owner`
6. `services_operating_teams.clear_planned_choice`
7. `task_service.TaskService.record_task_event`

## Touches

- [iteration_service](../modules/iteration_service.md)
- [query_limits](../modules/query_limits.md)
- [services_operating_teams](../modules/services_operating_teams.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `iteration_service.IterationService._reconcile_tasks_for_project_scope`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
