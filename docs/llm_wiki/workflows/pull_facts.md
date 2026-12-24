# pull_facts

**Entry point:** `delivery_evidence._pull_facts`
**Modules involved:** [delivery_merge_gate](../modules/delivery_merge_gate.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [github_status_service](../modules/github_status_service.md), [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md), [services_delivery_evidence](../modules/services_delivery_evidence.md)

> The merge and check facts of each submitted pull request, from the links already stored.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `github_links.pull_request_key`
2. `delivery_merge_gate.target_branches_by_project`
3. `github_links.pull_request_key`
4. `external_link_service.current_link_observation`
5. `github_links.full_commit_sha`
6. `github_status_service.parse_github_time`
7. `schemas_delivery_evidence.DeliveryChecks`

## Touches

- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [github_status_service](../modules/github_status_service.md)
- [schemas_delivery_evidence](../modules/schemas_delivery_evidence.md)
- [services_delivery_evidence](../modules/services_delivery_evidence.md)

## Behavior

This workflow starts at `delivery_evidence._pull_facts`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
