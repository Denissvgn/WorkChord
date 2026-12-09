# DeliveryDependencyService_remove

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.remove`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [not_found](../modules/not_found.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.lock_planning`
2. `task_service.TaskService`
3. `task_service.TaskService.get_by_id`
4. `not_found.NotFoundError`
5. `app_authority.require_project`
6. `task_service.TaskService.ensure_expected_version`
7. `task_service.TaskService.reserve_task_version`
8. `task_service.TaskService._require_unclaimed_structure`
9. `task_brief_service.clear_execution_evidence`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [not_found](../modules/not_found.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService.remove`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
