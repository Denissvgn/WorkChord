# PipelineReadService_page

**Entry point:** `pipeline_read_service.PipelineReadService.page`
**Modules involved:** [pipeline_filters](../modules/pipeline_filters.md), [pipeline_read_service](../modules/pipeline_read_service.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `pipeline_filters.has_task_filters`
2. `time.utc_now`
3. `review_provenance.ReworkReadCache`
4. `pipeline_filters.task_matches_pipeline_filters`
5. `schemas_agent.AgentPipelinePage`

## Touches

- [pipeline_filters](../modules/pipeline_filters.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pipeline_read_service.PipelineReadService.page`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
