# stale_reasons

**Entry point:** `merge_approval_service.stale_reasons`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [execution_planning_window](../modules/execution_planning_window.md), [github_links](../modules/github_links.md), [merge_approval_service](../modules/merge_approval_service.md)

> Why this approval can no longer close the task; empty while it still describes the current work.

``submission`` is the task's ``current_submission`` when a list read already holds it.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `execution_planning_window.task_context`
2. `delivery_merge_gate.current_submission`
3. `github_links.pull_request_key`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [github_links](../modules/github_links.md)
- [merge_approval_service](../modules/merge_approval_service.md)

## Behavior

This workflow starts at `merge_approval_service.stale_reasons`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
