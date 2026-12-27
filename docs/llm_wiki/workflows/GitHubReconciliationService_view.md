# GitHubReconciliationService_view

**Entry point:** `github_reconciliation_service.GitHubReconciliationService.view`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [github_status_service](../modules/github_status_service.md), [merge_approval_service](../modules/merge_approval_service.md), [task_replacement_service](../modules/task_replacement_service.md), [task_review_projection](../modules/task_review_projection.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `task_review_projection.has_current_acceptance`
2. `github_status_service.github_reads_refusal`
3. `task_replacement_service.relation_for`
4. `delivery_merge_gate.merge_hold`
5. `merge_approval_service.latest_for_task`
6. `merge_approval_service.receipt`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [task_replacement_service](../modules/task_replacement_service.md)
- [task_review_projection](../modules/task_review_projection.md)

## Behavior

This workflow starts at `github_reconciliation_service.GitHubReconciliationService.view`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
