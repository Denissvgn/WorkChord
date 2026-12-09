# close_on_verified_merge

**Entry point:** `merge_approval_service.close_on_verified_merge`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [merge_approval_service](../modules/merge_approval_service.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Close Implemented work from a person's or operator's held acceptance once its merge is verified.

The caller holds the task's context lock. Nothing happens unless the task's newest approval is a
person's or operator's pending approval that still describes the work and the merge of exactly that
delivery is verified. Acceptance is then checked again under the approver's own current authority,
with no deferral, and the close runs in a savepoint. A refusal (a lost role, a prerequisite still
open, a policy now on, ...) or an unexpected error leaves the task Implemented and the approval
pending with nothing written, and is recorded on the task once. It never fails the merge observation.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_merge_gate.merge_hold`
2. `task_brief_service.TaskBriefService.require_review`
3. `task_brief_service.TaskBriefService`
4. `task_service.TaskService`
5. `time.utc_now`
6. `task_service.TaskService.record_task_event`
7. `task_service.TaskService`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `merge_approval_service.close_on_verified_merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
