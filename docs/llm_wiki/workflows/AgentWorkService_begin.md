# AgentWorkService_begin

**Entry point:** `agent_work_service.AgentWorkService.begin`
**Modules involved:** [agent_routing_observability](../modules/agent_routing_observability.md), [agent_routing_service](../modules/agent_routing_service.md), [agent_service](../modules/agent_service.md), [agent_work_service](../modules/agent_work_service.md), [commands](../modules/commands.md), [delivery_dependency_service](../modules/delivery_dependency_service.md), [execution_planning_window](../modules/execution_planning_window.md), [maintenance_window_service](../modules/maintenance_window_service.md), [models_agent](../modules/models_agent.md), [not_found](../modules/not_found.md), [retained_planning_output](../modules/retained_planning_output.md), [review_provenance](../modules/review_provenance.md), [schemas_agent](../modules/schemas_agent.md), [supplier_limit_service](../modules/supplier_limit_service.md), [supplier_run_service](../modules/supplier_run_service.md), [task_service](../modules/task_service.md), [time](../modules/time.md)

> Atomically accept, fence, claim, run, and activate selected work.

## Sequence

<!-- Auto-generated static call-chain projection. Reviewed runtime ordering, branching, and side effects belong in Behavior. -->
1. `agent_service.validate_idempotency_key`
2. `agent_service.AgentPermissionError`
3. `not_found.NotFoundError`
4. `agent_service.AgentPermissionError`
5. `agent_service.AgentPermissionError`
6. `agent_service.AgentPermissionError`
7. `maintenance_window_service.require_start_admission`
8. `agent_service.AgentConflictError`
9. `agent_service.AgentConflictError`
10. `review_provenance.ReworkReadCache`
11. `retained_planning_output.recovery_attestation_hint`
12. `agent_routing_service.AgentRoutingConflictError`
13. `supplier_limit_service.SupplierLimitService.require_dispatchable`
14. `supplier_limit_service.SupplierLimitService`
15. `agent_routing_service.AgentRoutingConflictError`
16. `agent_routing_service.AgentRoutingConflictError`
17. `agent_routing_service.AgentRoutingConflictError`
18. `agent_routing_service.AgentRoutingConflictError`
19. `agent_routing_observability.record_routing_operational_event`
20. `agent_routing_service.AgentRoutingConflictError`
21. `agent_routing_observability.record_routing_operational_event`
22. `agent_routing_service.AgentRoutingConflictError`
23. `agent_routing_observability.opaque_value_digest`
24. `agent_service.AgentConflictError`
25. `delivery_dependency_service.DeliveryDependencyService.holds`
26. `delivery_dependency_service.DeliveryDependencyService`
27. `agent_service.AgentConflictError`
28. `agent_service.AgentConflictError`
29. `execution_planning_window.assignment_matches`
30. `task_service.TaskVersionConflictError`
31. `execution_planning_window.require_window_authority`
32. `time.utc_now`
33. `agent_service.AgentConflictError`
34. `time.utc_now`
35. `agent_service.AgentConflictError`
36. `review_provenance.different_publisher_required`
37. `review_provenance.actor_provenance`
38. `agent_routing_service.AgentRoutingConflictError`
39. `review_provenance.rework_binding_identity`
40. `agent_routing_service.AgentRoutingConflictError`
41. `models_agent.AgentRun`
42. `schemas_agent.declared_harness`
43. `schemas_agent.declared_harness`
44. `supplier_run_service.SupplierRunService.on_run_started`
45. `supplier_run_service.SupplierRunService`
46. `schemas_agent.AgentWorkBeginResponse`
47. `commands.commit_or_flush`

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
- [not_found](../modules/not_found.md)
- [retained_planning_output](../modules/retained_planning_output.md)
- [review_provenance](../modules/review_provenance.md)
- [schemas_agent](../modules/schemas_agent.md)
- [supplier_limit_service](../modules/supplier_limit_service.md)
- [supplier_run_service](../modules/supplier_run_service.md)
- [task_service](../modules/task_service.md)
- [time](../modules/time.md)

## Behavior

The worker presents the server-selected assignment and current queue revision. Begin rechecks task readiness and routing state, then creates the next claim generation and its run in one transaction. When the project requires different publishers for implementation and review, begin also requires a worker profile and an observed model that resolves to a publisher.
