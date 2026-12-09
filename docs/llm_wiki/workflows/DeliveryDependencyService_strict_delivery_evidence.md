# DeliveryDependencyService_strict_delivery_evidence

**Entry point:** `delivery_dependency_service.DeliveryDependencyService.strict_delivery_evidence`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [review_provenance](../modules/review_provenance.md), [time](../modules/time.md)

> Decide one visible leaf's delivery from its current submission and review.

A missing branch requires a review explicitly naming a submitted non-PR
artifact in JSON evidence as ``non_pr_deliverable``. Callers must not use
this decision for a hidden prerequisite.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `review_provenance.worker_submission_receipt`
3. `time.as_utc`
4. `time.as_utc`
5. `github_links.parse_github_url`
6. `github_links.parse_github_url`
7. `github_links.parse_github_url`
8. `github_reconciliation_service.GitHubReconciliationService._pull_links`
9. `github_reconciliation_service.GitHubReconciliationService`
10. `external_link_service.current_link_observation`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [review_provenance](../modules/review_provenance.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_dependency_service.DeliveryDependencyService.strict_delivery_evidence`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
