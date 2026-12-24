# record_approval

**Entry point:** `merge_approval_service.record_approval`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), [github_links](../modules/github_links.md), [identity_service](../modules/identity_service.md), [merge_approval_service](../modules/merge_approval_service.md), [task_merge_approval](../modules/task_merge_approval.md), [time](../modules/time.md)

> Keep a verified pass of the exact candidate without closing the task.

Refused as ``delivery_unidentified`` when the submission names no single commit to wait for.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_merge_gate.identified_submission`
2. `github_links.parse_github_url`
3. `task_merge_approval.TaskMergeApproval`
4. `identity_service.acting_principal_id`
5. `execution_planning_window.task_context`
6. `time.utc_now`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [identity_service](../modules/identity_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [task_merge_approval](../modules/task_merge_approval.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `merge_approval_service.record_approval`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
