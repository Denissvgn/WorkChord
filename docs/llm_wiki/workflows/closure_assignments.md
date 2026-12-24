# closure_assignments

**Entry point:** `review_workload.closure_assignments`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [merge_approval_service](../modules/merge_approval_service.md), [review_workload](../modules/review_workload.md)

> Only unmerged passes release capacity. Ready closures still need their owner, never a new verdict.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `merge_approval_service.latest_for_assignment`
3. `merge_approval_service.stale_reasons`
4. `merge_approval_service.latest_for_task`
5. `delivery_merge_gate.merge_hold`
6. `github_reconciliation_service.GitHubReconciliationService._pull_links`
7. `github_reconciliation_service.GitHubReconciliationService`
8. `github_links.pull_request_key`
9. `external_link_service.current_link_observation`
10. `external_link_service.current_link_observation`
11. `external_link_service.current_link_observation`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [merge_approval_service](../modules/merge_approval_service.md)
- [review_workload](../modules/review_workload.md)

## Behavior

This workflow starts at `review_workload.closure_assignments`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
