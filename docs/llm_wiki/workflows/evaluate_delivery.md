# evaluate_delivery

**Entry point:** `delivery_merge_gate.evaluate_delivery`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md)

> The hold of one submitted pull request against the task's pull request links, without reading anything.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `github_links.pull_request_key`
2. `external_link_service.current_link_observation`
3. `github_reconciliation_service.pull_state`
4. `github_reconciliation_service.pull_state`
5. `github_links.full_commit_sha`
6. `github_links.full_commit_sha`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)

## Behavior

This workflow starts at `delivery_merge_gate.evaluate_delivery`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
