# DeliveryDependencyService__accepted

**Entry point:** `delivery_dependency_service.DeliveryDependencyService._accepted`
**Modules involved:** [delivery_dependency_service](../modules/delivery_dependency_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_review_projection](../modules/task_review_projection.md), [task_service](../modules/task_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_review_projection.has_current_acceptance`
2. `task_service.TaskService._task_subtree_ids`
3. `task_service.TaskService`
4. `task_replacement_service.delivering_leaves`

## Touches

- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService._accepted`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
