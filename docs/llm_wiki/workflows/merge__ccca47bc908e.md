# merge__ccca47bc908e

**Entry point:** `delivery_evidence._merge`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_reconciliation_service](../modules/github_reconciliation_service.md), [github_status_service](../modules/github_status_service.md), [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md), [services_delivery_evidence](../modules/services_delivery_evidence.md)

> Read the merge state from the same evaluation that gates acceptance.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_merge_gate.evaluate_delivery`
2. `external_link_service.current_link_observation`
3. `github_links.full_commit_sha`
4. `schemas_delivery_evidence.DeliveryMerge`
5. `github_status_service.parse_github_time`
6. `github_status_service.parse_github_time`
7. `github_reconciliation_service.pull_state`
8. `external_link_service.current_link_observation`
9. `schemas_delivery_evidence.DeliveryMerge`
10. `schemas_delivery_evidence.DeliveryMerge`
11. `github_status_service.parse_github_time`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_reconciliation_service](../modules/github_reconciliation_service.md)
- [github_status_service](../modules/github_status_service.md)
- [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)

## Behavior

This workflow starts at `delivery_evidence._merge`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
