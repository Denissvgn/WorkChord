# GitHubReconciliationService__pull

**Entry point:** `github_reconciliation_service.GitHubReconciliationService._pull`
**Modules involved:** [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [github_status_service](../modules/github_status_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `external_link_service.current_link_observation`
2. `github_links.full_commit_sha`
3. `github_status_service.stored_error_code`
4. `github_status_service.parse_github_time`

## Touches

- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)

## Behavior

This workflow starts at `github_reconciliation_service.GitHubReconciliationService._pull`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
