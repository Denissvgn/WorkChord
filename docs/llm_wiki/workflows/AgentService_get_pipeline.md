# AgentService_get_pipeline

**Entry point:** `agent_service.AgentService.get_pipeline`
**Modules involved:** [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [authority](../modules/authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [query_limits](../modules/query_limits.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [services_work_metrics](../modules/services_work_metrics.md), [time](../modules/time.md)

> Fetch and segment all tasks in the agent pipeline columns.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `query_limits.CollectionLimitExceededError`
3. `agent_work_service.AgentWorkService`
4. `review_provenance.ReworkReadCache`
5. `agent_work_service.AgentWorkService.latest_recovery_events`
6. `authority.internal_authority`
7. `agent_work_service.AgentWorkService.policy_ancestry`
8. `services_work_metrics.effective_work_flags`
9. `delivery_dependency_service.DeliveryDependencyService.holds`
10. `delivery_dependency_service.DeliveryDependencyService`
11. `delivery_merge_gate.merge_hold`
12. `schemas_agent.AgentPipelineRecoveryTask`
13. `agent_work_service.AgentWorkService._start_blockers`
14. `time.as_utc`
15. `agent_work_service.AgentWorkService.recovery_signal`
16. `schemas_agent.AgentPipelineRecoveryTask`

## Touches

- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [authority](../modules/authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [query_limits](../modules/query_limits.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_service.AgentService.get_pipeline`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.

For an active task with no claim, running run, or queued or accepted execution assignment, the pipeline checks the latest recovery lifecycle event. When that event is a rejection with an outstanding rework hold, the task appears in `recovery_required` with a `rework_handoff` that identifies the PM as accountable and carries the hold reasons.
