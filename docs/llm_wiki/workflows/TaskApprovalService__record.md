# TaskApprovalService__record

**Entry point:** `task_approval_service.TaskApprovalService._record`
**Modules involved:** [app_authority](../modules/app_authority.md), [commands](../modules/commands.md), [models_task_approval](../modules/models_task_approval.md), [task_approval_service](../modules/task_approval_service.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `commands.PlanningConflict`
2. `commands.PlanningConflict`
3. `time.utc_now`
4. `commands.PlanningConflict`
5. `app_authority.internal_authority`
6. `models_task_approval.TaskApproval`

## Touches

- [app_authority](../modules/app_authority.md)
- [commands](../modules/commands.md)
- [models_task_approval](../modules/models_task_approval.md)
- [task_approval_service](../modules/task_approval_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `task_approval_service.TaskApprovalService._record`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
