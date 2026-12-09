# DeliveryMetricsService_report

**Entry point:** `delivery_metrics_service.DeliveryMetricsService.report`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_metrics](../modules/delivery_metrics.md), [delivery_metrics_service](../modules/delivery_metrics_service.md), [query_limits](../modules/query_limits.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.require_project`
2. `time.as_utc`
3. `time.utc_now`
4. `query_limits.CollectionLimitExceededError`
5. `query_limits.CollectionLimitExceededError`
6. `app_authority.internal_authority`
7. `time.as_utc`
8. `delivery_metrics.DeliveryQueueItem`
9. `time.as_utc`
10. `query_limits.CollectionLimitExceededError`
11. `time.as_utc`
12. `delivery_metrics.DeliveryQueueItem`
13. `time.as_utc`
14. `delivery_metrics.DeliveryMetricsResponse`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_metrics](../modules/delivery_metrics.md)
- [delivery_metrics_service](../modules/delivery_metrics_service.md)
- [query_limits](../modules/query_limits.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `delivery_metrics_service.DeliveryMetricsService.report`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
