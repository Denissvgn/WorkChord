# DeliveryDependencyService_add

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.add`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [models_delivery_dependency](../modules/models_delivery_dependency.md), [not_found](../modules/not_found.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `commands.lock_planning`
3. `task_service.TaskService`
4. `task_service.TaskService.get_by_id`
5. `not_found.NotFoundError`
6. `app_authority.require_project`
7. `not_found.NotFoundError`
8. `app_authority.require_project`
9. `task_service.TaskService.ensure_expected_version`
10. `task_service.TaskService.reserve_task_version`
11. `task_service.TaskService._require_unclaimed_structure`
12. `models_delivery_dependency.DeliveryDependency`
13. `task_brief_service.clear_execution_evidence`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [models_delivery_dependency](../modules/models_delivery_dependency.md)
- [not_found](../modules/not_found.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)

## Behavior

Requires edit permission on the dependent task, read permission on the target and the supplied task version. It locks shared planning before graph mutation, validates task/milestone cycles and clears stale current evidence while retaining history. Any failure rolls back the complete command.
