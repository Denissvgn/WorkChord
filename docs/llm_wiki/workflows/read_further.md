# read_further

**Entry point:** `delivery_time_github.read_further`
**Modules involved:** [delivery_time_github](../modules/delivery_time_github.md), [delivery_time_service](../modules/delivery_time_service.md), [github_links](../modules/github_links.md), [github_status_service](../modules/github_status_service.md)

> Read runs, first commits and containment for a task's pull requests, holding no lock.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `delivery_time_service.DeliveryTimeService`
2. `delivery_time_service.DeliveryTimeService.recorded`
3. `delivery_time_service.DeliveryTimeService.deployments_to_ask`
4. `github_links.pull_request_key`
5. `github_status_service.provider_error_code`

## Touches

- [delivery_time_github](../modules/delivery_time_github.md)
- [delivery_time_service](../modules/delivery_time_service.md)
- [github_links](../modules/github_links.md)
- [github_status_service](../modules/github_status_service.md)

## Behavior

This workflow starts at `delivery_time_github.read_further`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
