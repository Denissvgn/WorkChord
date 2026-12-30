# merges

**Entry point:** `delivery_time_service._merges`
**Modules involved:** [delivery_time_service](../modules/delivery_time_service.md), [external_link_service](../modules/external_link_service.md), [github_links](../modules/github_links.md), [services_delivery_time](../modules/services_delivery_time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `external_link_service.current_link_observation`
2. `services_delivery_time.parse_time`
3. `services_delivery_time.Entry`
4. `github_links.pull_request_key`
5. `github_links.full_commit_sha`

## Touches

- [delivery_time_service](../modules/delivery_time_service.md)
- [external_link_service](../modules/external_link_service.md)
- [github_links](../modules/github_links.md)
- [services_delivery_time](../modules/services_delivery_time.md)

## Behavior

This workflow starts at `delivery_time_service._merges`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
