# PipelineReadService_legacy

**Entry point:** `pipeline_read_service.PipelineReadService.legacy`
**Modules involved:** [pipeline_read_service](../modules/pipeline_read_service.md), [query_limits](../modules/query_limits.md), [review_provenance](../modules/review_provenance.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `query_limits.CollectionLimitExceededError`
2. `time.utc_now`
3. `review_provenance.ReworkReadCache`

## Touches

- [pipeline_read_service](../modules/pipeline_read_service.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pipeline_read_service.PipelineReadService.legacy`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
