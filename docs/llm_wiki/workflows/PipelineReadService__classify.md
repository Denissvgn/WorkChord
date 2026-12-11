# PipelineReadService__classify

**Entry point:** `pipeline_read_service.PipelineReadService._classify`
**Modules involved:** [agent_readiness](../modules/agent_readiness.md), [agent_work_service](../modules/agent_work_service.md), [pipeline_read_service](../modules/pipeline_read_service.md), [services_work_metrics](../modules/services_work_metrics.md), [time](../modules/time.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_work_service.AgentWorkService`
2. `agent_work_service.AgentWorkService.policy_ancestry`
3. `services_work_metrics.effective_work_flags`
4. `agent_work_service.AgentWorkService.latest_recovery_events`
5. `agent_work_service.AgentWorkService._start_blockers`
6. `time.as_utc`
7. `agent_work_service.AgentWorkService.recovery_signal`
8. `agent_readiness.evaluate_agent_readiness`

## Touches

- [agent_readiness](../modules/agent_readiness.md)
- [agent_work_service](../modules/agent_work_service.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `pipeline_read_service.PipelineReadService._classify`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
