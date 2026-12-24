# AgentWorkService_list_recovery_tasks

**Entry point:** `agent_work_service.AgentWorkService.list_recovery_tasks`
**Modules involved:** [agent_work_service](../modules/agent_work_service.md), [execution_planning_window](../modules/execution_planning_window.md), [retained_work](../modules/retained_work.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [services_work_metrics](../modules/services_work_metrics.md), [time](../modules/time.md)

> Return typed active/resolved recovery diagnoses and ownership tuples.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `time.utc_now`
2. `review_provenance.ReworkReadCache`
3. `time.as_utc`
4. `time.as_utc`
5. `execution_planning_window.window_authority_matches`
6. `retained_work.retained_work`
7. `schemas_agent.AgentRecoveryItem`
8. `services_work_metrics.effective_work_flags`
9. `schemas_agent.AgentRecoveryListResponse`

## Touches

- [agent_work_service](../modules/agent_work_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [retained_work](../modules/retained_work.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [services_work_metrics](../modules/services_work_metrics.md)
- [time](../modules/time.md)

## Behavior

This workflow starts at `agent_work_service.AgentWorkService.list_recovery_tasks`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
