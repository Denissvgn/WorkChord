# TaskDomainService_command

**Entry point:** `task_domain_service.TaskDomainService.command`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [not_found](../modules/not_found.md), [snapshot_service](../modules/snapshot_service.md), [task_brief_service](../modules/task_brief_service.md), [task_domain_service](../modules/task_domain_service.md), [task_status_log](../modules/task_status_log.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `not_found.NotFoundError`
3. `app_authority.AuthorityError`
4. `snapshot_service.SnapshotService`
5. `time.utc_now`
6. `task_brief_service.clear_acceptance`
7. `task_brief_service.clear_acceptance`
8. `task_brief_service.clear_acceptance`
9. `commands.current_command`
10. `task_status_log.TaskStatusLog`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [not_found](../modules/not_found.md)
- [snapshot_service](../modules/snapshot_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_domain_service](../modules/task_domain_service.md)
- [task_status_log](../modules/task_status_log.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `task_domain_service.TaskDomainService.command`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
