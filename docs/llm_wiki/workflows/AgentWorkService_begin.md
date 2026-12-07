# AgentWorkService_begin

**Entry point:** `agent_work_service.AgentWorkService.begin`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [execution_planning_window](../modules/execution_planning_window.md), [maintenance_window_service](../modules/maintenance_window_service.md), [models_agent](../modules/models_agent.md), [retained_planning_output](../modules/retained_planning_output.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_run_service](../modules/supplier_run_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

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
12. `supplier_limit_service.SupplierLimitService.require_dispatchable`
13. `supplier_limit_service.SupplierLimitService`
14. `agent_routing_service.AgentRoutingConflictError`
15. `agent_routing_service.AgentRoutingConflictError`
16. `agent_routing_service.AgentRoutingConflictError`
17. `agent_routing_service.AgentRoutingConflictError`
18. `agent_routing_observability.record_routing_operational_event`
19. `agent_routing_service.AgentRoutingConflictError`
20. `agent_routing_observability.record_routing_operational_event`
21. `agent_routing_service.AgentRoutingConflictError`
22. `agent_routing_observability.opaque_value_digest`
23. `agent_service.AgentConflictError`
24. `delivery_dependency_service.DeliveryDependencyService.holds`
25. `delivery_dependency_service.DeliveryDependencyService`
26. `agent_service.AgentConflictError`
27. `agent_service.AgentConflictError`
28. `execution_planning_window.assignment_matches`
29. `task_service.TaskVersionConflictError`
30. `execution_planning_window.require_window_authority`
31. `time.utc_now`
32. `agent_service.AgentConflictError`
33. `time.utc_now`
34. `agent_service.AgentConflictError`
35. `review_provenance.different_publisher_required`
36. `review_provenance.actor_provenance`
37. `agent_routing_service.AgentRoutingConflictError`
38. `review_provenance.rework_binding_identity`
39. `agent_routing_service.AgentRoutingConflictError`
40. `models_agent.AgentRun`
41. `schemas_agent.declared_harness`
42. `schemas_agent.declared_harness`
43. `supplier_run_service.SupplierRunService.on_run_started`
44. `supplier_run_service.SupplierRunService`
45. `schemas_agent.AgentWorkBeginResponse`
46. `commands.commit_or_flush`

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
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The worker presents the server-selected assignment and current queue revision. Begin rechecks task readiness and routing state, and refuses early when the agent's supplier quota, cost total or allocation is used up or its subscription account holds dispatch. It then creates the next claim generation and its run in one transaction; starting the run reserves its expected supplier charge under the account lock and is refused if the limit no longer allows it. When the project requires different publishers for implementation and review, begin also requires a worker profile and an observed model that resolves to a publisher.
