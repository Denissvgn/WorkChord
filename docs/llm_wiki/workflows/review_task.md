# review_task

**Entry point:** `task_domain.review_task`
**Modules involved:** [merge_approval_service](../modules/merge_approval_service.md), [routers_task_domain](../modules/routers_task_domain.md), [task_brief_service](../modules/task_brief_service.md), [task_service](../modules/task_service.md)

> Accept or reject resolved work.

An accept while the delivery pull request is not verified as merged records *accepted,
awaiting merge* for the independent reviewer, or for an operator with the review override
and a written reason: the task stays Implemented, the response carries the approval's
receipt in ``merge_approval``, and the task closes when WorkChord verifies the merge.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_brief_service.TaskBriefService`
2. `task_service.TaskService.task_to_response`
3. `task_service.TaskService`
4. `merge_approval_service.receipt`

## Touches

- [merge_approval_service](../modules/merge_approval_service.md)
- [routers_task_domain](../modules/routers_task_domain.md)
- [task_brief_service](../modules/task_brief_service.md)
- [task_service](../modules/task_service.md)

## Behavior

This workflow starts at `task_domain.review_task`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
