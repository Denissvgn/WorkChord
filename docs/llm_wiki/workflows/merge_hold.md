# merge_hold

**Entry point:** `delivery_merge_gate.merge_hold`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md)

> The reason this task cannot be accepted yet, or None when its delivery merge is verified or not required.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `github_reconciliation_service.GitHubReconciliationService._pull_links`
2. `github_reconciliation_service.GitHubReconciliationService`
3. `github_links.pull_request_key`
4. `external_link_service.current_link_observation`
5. `github_reconciliation_service.pull_state`
6. `github_reconciliation_service.pull_state`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)

## Behavior

This workflow starts at `delivery_merge_gate.merge_hold`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
