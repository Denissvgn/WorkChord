# AgentWorkService_begin

**Entry point:** `agent_work_service.AgentWorkService.begin`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [execution_planning_window](../modules/execution_planning_window.md), [maintenance_window_service](../modules/maintenance_window_service.md), [models_agent](../modules/models_agent.md), [retained_planning_output](../modules/retained_planning_output.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Atomically accept, fence, claim, run, and activate selected work.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.AgentPermissionError`
3. `agent_service.AgentPermissionError`
4. `agent_service.AgentPermissionError`
5. `agent_service.AgentPermissionError`
6. `maintenance_window_service.require_start_admission`
7. `agent_service.AgentConflictError`
8. `agent_service.AgentConflictError`
9. `review_provenance.ReworkReadCache`
10. `retained_planning_output.recovery_attestation_hint`
11. `agent_routing_service.AgentRoutingConflictError`
12. `agent_routing_service.AgentRoutingConflictError`
13. `agent_routing_service.AgentRoutingConflictError`
14. `agent_routing_service.AgentRoutingConflictError`
15. `agent_routing_service.AgentRoutingConflictError`
16. `agent_routing_observability.record_routing_operational_event`
17. `agent_routing_service.AgentRoutingConflictError`
18. `agent_routing_observability.record_routing_operational_event`
19. `agent_routing_service.AgentRoutingConflictError`
20. `agent_routing_observability.opaque_value_digest`
21. `agent_service.AgentConflictError`
22. `delivery_dependency_service.DeliveryDependencyService.holds`
23. `delivery_dependency_service.DeliveryDependencyService`
24. `agent_service.AgentConflictError`
25. `agent_service.AgentConflictError`
26. `execution_planning_window.assignment_matches`
27. `task_service.TaskVersionConflictError`
28. `execution_planning_window.require_window_authority`
29. `time.utc_now`
30. `agent_service.AgentConflictError`
31. `time.utc_now`
32. `agent_service.AgentConflictError`
33. `review_provenance.different_publisher_required`
34. `review_provenance.actor_provenance`
35. `agent_routing_service.AgentRoutingConflictError`
36. `review_provenance.rework_binding_identity`
37. `agent_routing_service.AgentRoutingConflictError`
38. `models_agent.AgentRun`
39. `schemas_agent.declared_harness`
40. `schemas_agent.declared_harness`
41. `schemas_agent.AgentWorkBeginResponse`
42. `commands.commit_or_flush`

## Touches

- [agent_routing_observability](../modules/agent_routing_observability.md)
- [agent_routing_service](../modules/agent_routing_service.md)
- [agent_service](../modules/agent_service.md)
- [agent_work_service](../modules/agent_work_service.md)
- [commands](../modules/commands.md)
- [delivery_dependency_service](../modules/delivery_dependency_service.md)
- [execution_planning_window](../modules/execution_planning_window.md)
- [maintenance_window_service](../modules/maintenance_window_service.md)
- [models_agent](../modules/models_agent.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The worker presents the server-selected assignment and current queue revision. Begin rechecks task readiness and routing state, then creates the next claim generation and its run in one transaction. When the project requires different publishers for implementation and review, begin also requires a worker profile and an observed model that resolves to a publisher.
