# record_held_acceptance

**Entry point:** `merge_approval_service.record_held_acceptance`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), [github_links](../modules/github_links.md), [identity_service](../modules/identity_service.md), [merge_approval_service](../modules/merge_approval_service.md), [task_merge_approval](../modules/task_merge_approval.md), [time](../modules/time.md)

> Keep a person's or operator's accept of the exact submitted delivery without closing the task.

The caller has run every acceptance check except the merge. The approval is attributed to the
acting principal; work without an attributable person or operator is refused. Returns the
approval and whether it is new: a repeated accept of the same delivery keeps the first.
Refused as ``delivery_unidentified`` when the submission names no single commit to wait for.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `identity_service.acting_principal_id`
2. `app_authority.AuthorityError`
3. `delivery_merge_gate.identified_submission`
4. `github_links.parse_github_url`
5. `task_merge_approval.TaskMergeApproval`
6. `execution_planning_window.task_context`
7. `time.utc_now`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [task_merge_approval](../modules/task_merge_approval.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `merge_approval_service.record_held_acceptance`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
