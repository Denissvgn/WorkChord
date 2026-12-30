# reviews

**Entry point:** `delivery_time_service._reviews`
**Modules involved:** [delivery_time_service](../modules/delivery_time_service.md), [github_links](../modules/github_links.md), [services_delivery_time](../modules/services_delivery_time.md), [time](../modules/time.md)

> Each review from the later of assignment and submission to its verdict, waiting for the reviewer included.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.as_utc`
2. `services_delivery_time.Entry`
3. `services_delivery_time.parse_time`
4. `github_links.pull_request_key`
5. `github_links.commit_url_sha`
6. `services_delivery_time.Entry`
7. `services_delivery_time.parse_time`

## Touches

- [delivery_time_service](../modules/delivery_time_service.md)
- [github_links](../modules/github_links.md)
- [services_delivery_time](../modules/services_delivery_time.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_time_service._reviews`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
