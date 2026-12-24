# DeliveryDependencyService_reconcile

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.reconcile`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [task_brief_service](../modules/task_brief_service.md), [task_context_revision_service](../modules/task_context_revision_service.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `commands.PlanningConflict`
3. `app_authority.internal_authority`
4. `app_authority.internal_authority`
5. `task_service.TaskService.reserve_task_version`
6. `task_service.TaskService`
7. `task_context_revision_service.record_shared_prerequisite_change`
8. `task_brief_service.clear_execution_evidence`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_context_revision_service](../modules/task_context_revision_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService.reconcile`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
