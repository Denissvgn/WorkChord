# TaskBulkOperationService__build_update

**Entry point:** `task_bulk_operation_service.TaskBulkOperationService._build_update`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [models_task](../modules/models_task.md), [schemas_task](../modules/schemas_task.md), [task_bulk_operation_service](../modules/task_bulk_operation_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `schemas_task.TaskUpdate`
2. `models_task.TaskStatus`
3. `delivery_merge_gate.require_merged_delivery`
4. `schemas_task.TaskUpdate`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [models_task](../modules/models_task.md)
- [schemas_task](../modules/schemas_task.md)
- [task_bulk_operation_service](../modules/task_bulk_operation_service.md)

## Behavior

This workflow starts at `task_bulk_operation_service.TaskBulkOperationService._build_update`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
