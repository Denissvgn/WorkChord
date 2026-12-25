# PipelineReadService__responses

**Entry point:** `pipeline_read_service.PipelineReadService._responses`
**Modules involved:** [app_authority](../modules/app_authority.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [delivery_merge_gate](../modules/delivery_merge_gate.md), [pipeline_read_service](../modules/pipeline_read_service.md), [schemas_agent](../modules/schemas_agent.md), [task_approval_service](../modules/task_approval_service.md)

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `app_authority.internal_authority`
2. `delivery_dependency_service.DeliveryDependencyService.holds`
3. `delivery_dependency_service.DeliveryDependencyService`
4. `delivery_merge_gate.merge_hold`
5. `schemas_agent.AgentPipelineRecoveryTask`
6. `task_approval_service.annotate`

## Touches

- [app_authority](../modules/app_authority.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [delivery_merge_gate](../modules/delivery_merge_gate.md)
- [pipeline_read_service](../modules/pipeline_read_service.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_approval_service](../modules/task_approval_service.md)

## Behavior

This workflow starts at `pipeline_read_service.PipelineReadService._responses`. The generated sequence is a bounded static projection; runtime ordering, branching, and side effects require source-level confirmation.
