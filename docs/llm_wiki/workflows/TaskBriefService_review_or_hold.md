# TaskBriefService_review_or_hold

**Entry point:** `task_brief_service.TaskBriefService.review_or_hold`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [merge_approval_service](../modules/merge_approval_service.md), [task_brief_service](../modules/task_brief_service.md)

> Review resolved work; with ``hold_on_merge`` an accept on a merge hold records accepted, awaiting merge.

Returns the task and, for a held accept, its pending approval. The task then stays
Implemented and closes when WorkChord verifies the merge of exactly that delivery.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.AuthorityError`
2. `delivery_merge_gate.merge_hold`
3. `merge_approval_service.record_held_acceptance`
4. `merge_approval_service.approval_event`
5. `merge_approval_service.mark_closed_by_review`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [task_brief_service](../modules/task_brief_service.md)

## Behavior

This workflow starts at `task_brief_service.TaskBriefService.review_or_hold`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
