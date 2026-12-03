# TaskBulkOperationService__status_transition_error

**Entry point:** `task_bulk_operation_service.TaskBulkOperationService._status_transition_error`
**Modules involved:** [language_service](../modules/language_service.md), [task_bulk_operation_service](../modules/task_bulk_operation_service.md), [task_root_blocker_service](../modules/task_root_blocker_service.md), [task_status_service](../modules/task_status_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `language_service.invalid_status_transition_message`
2. `task_status_service.auto_schedule_blockers`
3. `language_service.task_requires_schedule_message`
4. `task_root_blocker_service.TaskRootBlockerService.root_blocker`
5. `task_root_blocker_service.TaskRootBlockerService`
6. `language_service.incomplete_dependency_message`
7. `task_root_blocker_service.root_blocker_suffix`

## Touches

- [language_service](../modules/language_service.md)
- [task_bulk_operation_service](../modules/task_bulk_operation_service.md)
- [task_root_blocker_service](../modules/task_root_blocker_service.md)
- [task_status_service](../modules/task_status_service.md)

## Behavior

This workflow starts at `task_bulk_operation_service.TaskBulkOperationService._status_transition_error`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
